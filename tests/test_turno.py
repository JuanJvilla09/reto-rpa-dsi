"""Pruebas con datos ficticios. Nunca se leen los anexos del proyecto."""

import subprocess
import sys
import tempfile
import unittest
from io import StringIO
from pathlib import Path

from script import analizar_colas, analizar_log, analizar_tablero


LOG = """# Informe de prueba
2026-01-01 01:00:00 UTC INFO   [turno] Inicio
2026-01-01 01:00:01 UTC DEBUG  [bot] paciente nombre=MARCA_A MARCA_B documento=DOC_TEST diagnostico=DX_TEST
2026-01-01 01:00:02 UTC WARN   [host] Demora
2026-01-01 01:00:03 UTC ERROR  [kernel] Out of memory
    [... 5 lineas identicas de "espera
         agotada" ...]
2026-01-01 01:01:00 UTC ERROR  [bot] Segundo fallo
2026-01-01 01:02:00 UTC FATAL  [turno] Reinicios agotados
"""

CABECERA = "bot,fecha,ejecuciones_esperadas,tasa_exito,duracion_promedio_min\n"
TABLERO = CABECERA + """bot_lento,2026-01-05,1,100%,16
bot_lento,2026-01-02,1,99%,10
bot_lento,2026-01-03,1,100%,12
bot_lento,2026-01-01,1,100%,8
bot_lento,2026-01-04,1,100%,60
bot_normal,2026-01-01,1,100%,10
bot_normal,2026-01-02,1,100%,10
bot_normal,2026-01-03,1,100%,10
bot_normal,2026-01-04,0,0%,0
bot_normal,2026-01-05,1,100%,15
"""

COLAS = """== PARTE 1 · ESTADO DE COLAS ==
cola     mensajes_listos  sin_confirmar  consumidores  edad_mensaje_mas_antiguo
q.pendiente          1     0     0     1 minuto
q.activa           200     1     2     2 minutos
q.vacia              0     0     0     -
q.limite.dlq       100     0     0     1 día
q.grande.dlq       101     0     0     1 día

== PARTE 2 · MUESTRA ==
q.ignorar            8     0     0     1 día
"""


class LogTest(unittest.TestCase):
    def test_cuenta_solo_eventos_visibles_y_convierte_el_primer_error(self):
        resumen, _ = analizar_log(StringIO(LOG))
        self.assertEqual(resumen[0], "DEBUG: 1 | INFO: 1 | WARN: 1 | ERROR: 2 | FATAL: 1")
        self.assertIn("fuera del conteo): 5", resumen[1])
        self.assertIn("2026-01-01 01:00:03 UTC", resumen[2])
        self.assertIn("2025-12-31 20:00:03 Colombia", resumen[2])
        self.assertIn("Out of memory", resumen[2])

    def test_sin_error_informa_ceros(self):
        resumen, pacientes = analizar_log(["2026-01-01 00:00:00 UTC INFO inicio"])
        self.assertIn("ERROR: 0", resumen[0])
        self.assertIn("Sin ERROR", resumen[2])
        self.assertFalse(pacientes)

    def test_primer_error_con_datos_tambien_se_oculta(self):
        linea = ('2026-02-03 03:00:00 UTC ERROR [bot] '
                 '{"documento":"DOC_SECRETO", "diagnóstico":"VALOR, RESERVADO", '
                 '"nombre":"PRUEBA PRIVADA"}')
        resumen, pacientes = analizar_log([linea])
        self.assertEqual(len(pacientes), 1)
        for salida in (resumen[2], pacientes[0]):
            self.assertIn("ocultos", salida)
            for marca in ("DOC_SECRETO", "VALOR", "RESERVADO", "PRUEBA", "PRIVADA"):
                self.assertNotIn(marca, salida)


class TableroTest(unittest.TestCase):
    def test_compara_tres_primeros_por_fecha_y_excluye_el_50_exacto(self):
        demoras, _ = analizar_tablero(StringIO(TABLERO))
        self.assertEqual(len(demoras), 1)
        self.assertIn("bot_lento", demoras[0])
        self.assertIn("10.00 min", demoras[0])
        self.assertIn("+60.00%", demoras[0])

    def test_excluye_dias_sin_programacion_y_exitos_del_100(self):
        _, fallos = analizar_tablero(StringIO(TABLERO))
        self.assertEqual(fallos, ["bot_lento | 2026-01-02 | 99%"])

    def test_dia_sin_programar_no_reduce_la_duracion_media(self):
        datos = TABLERO + "bot_normal,2025-12-31,0,,\n"
        demoras, _ = analizar_tablero(StringIO(datos))
        self.assertEqual(len(demoras), 1)
        self.assertIn("bot_lento", demoras[0])

    def test_cero_inicial_y_ultimo_dia_sin_programar(self):
        filas = CABECERA + "".join(
            f"bot_prueba,2026-02-0{i},1,100%,0\n" for i in range(1, 4)
        )
        demoras, _ = analizar_tablero(StringIO(filas + "bot_prueba,2026-02-04,1,100%,5\n"))
        self.assertEqual(demoras, [])
        dias = TABLERO + "bot_lento,2026-01-06,0,0%,0\n"
        self.assertEqual(analizar_tablero(StringIO(dias))[0], [])


class ColasTest(unittest.TestCase):
    def test_separa_dlq_de_trabajo_e_ignora_muestras_y_limite(self):
        trabajo, dlq = analizar_colas(StringIO(COLAS))
        self.assertEqual(trabajo, ["q.pendiente | 1 en espera | 0 consumidores"])
        self.assertEqual(dlq, ["q.grande.dlq | 101 mensajes"])

    def test_pendientes_de_confirmacion_no_son_trabajo_en_espera(self):
        datos = """cola mensajes_listos sin_confirmar consumidores
q.sin_listos 0 2 0
q.limite.dlq 100 1 0
"""
        trabajo, dlq = analizar_colas(StringIO(datos))
        self.assertEqual(trabajo, [])
        self.assertEqual(dlq, ["q.limite.dlq | 101 mensajes"])


class ProgramaTest(unittest.TestCase):
    def setUp(self):
        entorno = tempfile.TemporaryDirectory()
        self.addCleanup(entorno.cleanup)
        self.raiz = Path(entorno.name)
        self.entradas = self.raiz / "anexos"
        self.entradas.mkdir()
        for nombre, datos in [("A.log", LOG), ("B.csv", TABLERO), ("C.txt", COLAS)]:
            (self.entradas / nombre).write_text(datos, encoding="utf-8-sig")

    def ejecutar(self):
        programa = Path(__file__).resolve().parents[1] / "script.py"
        return subprocess.run(
            [sys.executable, "-X", "utf8", str(programa)],
            cwd=self.raiz, capture_output=True, encoding="utf-8",
        )

    def test_reporte_completo_sin_datos_del_paciente(self):
        resultado = self.ejecutar()
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertEqual(resultado.stderr, "")
        for dato in (
            "Primer ERROR", "Línea 3", "ocultos", "+60.00%", "99%",
            "q.pendiente", "q.grande.dlq",
        ):
            self.assertIn(dato, resultado.stdout)
        for marca in ("MARCA_A", "MARCA_B", "DOC_TEST", "DX_TEST"):
            self.assertNotIn(marca, resultado.stdout)

    def test_entradas_invalidas_sin_volcar_datos_ni_reporte_parcial(self):
        casos = [
            ("A.log", b"\xff VALOR_PRIVADO"),
            ("B.csv", b"bot,fecha\nbot_demo,2026-01-01\n"),
            ("B.csv", TABLERO.replace("99%", "VALOR_PRIVADO").encode()),
            ("B.csv", (CABECERA + "bot_demo,2026-01-01\n").encode()),
            ("C.txt", b"cola mensajes_listos sin_confirmar consumidores\n"),
        ]
        for nombre, datos in casos:
            with self.subTest(archivo=nombre):
                ruta = self.entradas / nombre
                original = ruta.read_bytes()
                ruta.write_bytes(datos)
                resultado = self.ejecutar()
                ruta.write_bytes(original)
                self.assertEqual(resultado.returncode, 1)
                self.assertEqual(resultado.stdout, "")
                self.assertIn(nombre, resultado.stderr)
                self.assertNotIn("VALOR_PRIVADO", resultado.stderr)
                self.assertNotIn("Traceback", resultado.stderr)

    def test_falta_un_archivo(self):
        (self.entradas / "C.txt").unlink()
        resultado = self.ejecutar()
        self.assertEqual(resultado.returncode, 1)
        self.assertIn("C.txt", resultado.stderr)
        self.assertEqual(resultado.stdout, "")
