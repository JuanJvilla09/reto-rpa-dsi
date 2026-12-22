"""Resumen del turno RPA a partir de los tres anexos locales."""

import csv
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, DecimalException
from pathlib import Path

NIVELES = ("DEBUG", "INFO", "WARN", "ERROR", "FATAL")
COLOMBIA = timezone(timedelta(hours=-5))  # UTC-5, también en Windows sin tzdata
UMBRAL_AUMENTO = 50
UMBRAL_DLQ = 100

EVENTO = re.compile(
    r"^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\s+UTC\s+"
    r"(DEBUG|INFO|WARN|ERROR|FATAL)\b\s*(.*)$"
)
OMISION = re.compile(r"(\d+)\s+l[ií]neas\s+(?:id[eé]nticas|omitidas)", re.I)
PACIENTE = re.compile(
    r"paciente|nombre|documento|diagn[oó]stico|c[eé]dula|\b(?:doc|dx|cc)\b", re.I
)
IDENTIFICADOR = re.compile(r"[a-zA-Z][\w.-]*")


def analizar_log(lineas):
    conteo = Counter()
    omitidas = 0
    primero = None
    pacientes = []
    for numero, linea in enumerate(lineas, 1):
        evento = EVENTO.match(linea.strip())
        if not evento:
            nota = OMISION.search(linea)
            if nota:
                omitidas += int(nota[1])
            continue

        fecha, nivel, mensaje = evento.groups()
        conteo[nivel] += 1
        if PACIENTE.search(mensaje):
            # Ocultar el mensaje entero protege también valores con espacios y comas.
            mensaje = "[nombre, documento y diagnóstico ocultos]"
            pacientes.append(f"Línea {numero} | {fecha} UTC | {nivel} | {mensaje}")

        if nivel == "ERROR" and primero is None:
            utc = datetime.fromisoformat(fecha).replace(tzinfo=timezone.utc)
            local = utc.astimezone(COLOMBIA)
            primero = (
                f"Primer ERROR: {fecha} UTC | {local:%Y-%m-%d %H:%M:%S} Colombia "
                f"| {mensaje}"
            )

    if not conteo:
        raise ValueError("Sin eventos reconocibles")
    resumen = [
        " | ".join(f"{nivel}: {conteo[nivel]}" for nivel in NIVELES),
        f"Líneas omitidas según el extracto (fuera del conteo): {omitidas}",
        primero or "Sin ERROR visible.",
    ]
    return resumen, pacientes


@dataclass
class Dia:
    fecha: date
    esperadas: int
    tasa: Decimal
    duracion: Decimal


def decimal(texto):
    valor = Decimal(texto.strip().replace(",", "."))
    if not valor.is_finite() or valor < 0:
        raise ValueError("Valor fuera de rango")
    return valor


def leer_tablero(lineas):
    por_bot = defaultdict(list)
    registros = set()
    lector = csv.DictReader(lineas, strict=True)
    columnas = {"bot", "fecha", "ejecuciones_esperadas", "tasa_exito", "duracion_promedio_min"}
    if not columnas.issubset(lector.fieldnames or []):
        raise ValueError("Faltan columnas del tablero")
    for fila in lector:
        if None in fila or None in fila.values():
            raise ValueError("Cantidad de columnas incorrecta")
        bot = fila["bot"].strip()
        fecha = date.fromisoformat(fila["fecha"].strip())
        if not IDENTIFICADOR.fullmatch(bot) or (bot, fecha) in registros:
            raise ValueError("Bot o fecha incorrectos")
        registros.add((bot, fecha))
        esperadas = int(fila["ejecuciones_esperadas"])
        if esperadas == 0:
            # Conservar la fecha para reconocer un último día sin programación.
            por_bot[bot].append(Dia(fecha, 0, Decimal(0), Decimal(0)))
            continue
        tasa = decimal(fila["tasa_exito"].strip().rstrip("%"))
        duracion = decimal(fila["duracion_promedio_min"])
        if esperadas < 0 or tasa > 100:
            raise ValueError("Indicadores fuera de rango")
        por_bot[bot].append(Dia(fecha, esperadas, tasa, duracion))
    if not por_bot:
        raise ValueError("Sin datos en el tablero")
    return por_bot


def analizar_tablero(lineas):
    demoras, fallos = [], []
    for bot, dias in sorted(leer_tablero(lineas).items()):
        dias.sort(key=lambda dia: dia.fecha)
        programados = [dia for dia in dias if dia.esperadas > 0]
        for dia in programados:
            if dia.tasa < 100:
                fallos.append(f"{bot} | {dia.fecha} | {dia.tasa}%")

        ultimo = dias[-1]
        if not ultimo.esperadas or len(programados) < 4:
            continue
        # Calcular el porcentaje sin redondear antes la media de los tres días.
        suma = sum(dia.duracion for dia in programados[:3])
        if suma == 0:
            continue
        aumento = (ultimo.duracion * 3 - suma) * 100 / suma
        if aumento > UMBRAL_AUMENTO:
            demoras.append(
                f"{bot} | {ultimo.fecha} | promedio inicial: {suma / 3:.2f} min | "
                f"último día: {ultimo.duracion} min | +{aumento:.2f}%"
            )
    return demoras, fallos


def analizar_colas(lineas):
    trabajo, errores = [], []
    en_tabla = False
    hay_colas = False
    for linea in lineas:
        campos = linea.split()
        if campos[:4] == ["cola", "mensajes_listos", "sin_confirmar", "consumidores"]:
            en_tabla = True
            continue
        if not en_tabla or not campos:
            continue
        if campos[0].startswith("=="):
            break  # Las secciones siguientes son muestras, no filas de la tabla.
        cola = campos[0]
        if not IDENTIFICADOR.fullmatch(cola):
            raise ValueError("Identificador de cola incorrecto")
        listos, sin_confirmar, consumidores = map(int, campos[1:4])
        if min(listos, sin_confirmar, consumidores) < 0:
            raise ValueError("Conteo negativo")
        hay_colas = True
        if cola.lower().endswith(".dlq"):
            total = listos + sin_confirmar
            if total > UMBRAL_DLQ:
                errores.append(f"{cola} | {total} mensajes")
        elif listos > 0 and consumidores == 0:
            trabajo.append(f"{cola} | {listos} en espera | 0 consumidores")
    if not hay_colas:
        raise ValueError("Falta la tabla de colas o está vacía")
    return trabajo, errores


def leer(ruta, analizar):
    try:
        with ruta.open(encoding="utf-8-sig", newline="") as archivo:
            return analizar(archivo)
    except (OSError, ValueError, csv.Error, DecimalException, OverflowError):
        # Las excepciones de conversión pueden incluir datos del archivo.
        raise ValueError(
            f"Revisa {ruta.name}: archivo ausente, ilegible o con formato inválido."
        ) from None


def generar_reporte(carpeta):
    log, pacientes = leer(carpeta / "A.log", analizar_log)
    demoras, fallos = leer(carpeta / "B.csv", analizar_tablero)
    trabajo, errores = leer(carpeta / "C.txt", analizar_colas)
    return "\n".join([
        "1. Eventos visibles de A.log", *log,
        "\n2. Líneas de pacientes enmascaradas", *(pacientes or ["Sin coincidencias."]),
        f"\n3. Aumento de duración > {UMBRAL_AUMENTO}% (último día frente a los tres primeros programados)",
        *(demoras or ["Sin alertas."]),
        "\n4. Días programados con éxito inferior al 100%", *(fallos or ["Sin alertas."]),
        "\n5. Colas de RabbitMQ",
        "Trabajo pendiente sin consumidores:", *(trabajo or ["Sin alertas."]),
        f"Colas de errores (DLQ) con más de {UMBRAL_DLQ} mensajes:", *(errores or ["Sin alertas."]),
    ])


def main():
    try:
        print(generar_reporte(Path("anexos")))
    except ValueError as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
