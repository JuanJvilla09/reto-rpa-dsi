# Analizador del turno RPA
Python 3.7 o posterior, solo biblioteca estándar. Ejecuta los comandos desde la raíz del proyecto.
Guarda las entradas locales en UTF-8 en `anexos/A.log`, `anexos/B.csv` y `anexos/C.txt`.
El CSV debe incluir su encabezado y C debe conservar la tabla de colas de la parte 1.
- Pruebas con datos ficticios: `python3 -X utf8 -m unittest discover -s tests -v`
- Informe en consola: `python3 -X utf8 script.py`
- En Windows sustituye `python3` por `py -3`.
El informe distingue las omisiones del log, compara duraciones con los tres primeros días programados y separa las DLQ.
Para entregar `SALIDA.txt`, guarda y revisa el informe en privado según [INSTRUCCIONES.txt](INSTRUCCIONES.txt). No publiques los anexos.
