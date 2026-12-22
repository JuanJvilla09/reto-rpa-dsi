# Reglas de trabajo para el reto de RPA Operations Analyst

## Alcance y autonomía

- El candidato dirige el análisis, valida las conclusiones y debe poder defender y modificar cada entrega en vivo.
- Trabaja en local y solo en la etapa solicitada. Explica los cambios y cómo verificarlos. Espera la validación del candidato antes de pasar a la siguiente parte.
- No configures servicios externos, publiques el repositorio, envíes mensajes ni actúes en producción. Los mensajes de CLIENTE.md son borradores de una simulación.
- No alteres archivos del candidato ajenos a la tarea. Si existe trabajo previo, consérvalo y revisa las diferencias antes de integrarlo.

## Datos y evidencias

- Trata los datos sintéticos como reales. No abras, copies ni envíes el correo, los anexos originales, anexos/, privado/ ni conversaciones sin depurar. El archivo .gitignore solo controla Git.
- Usa ejemplos ficticios aislados para las pruebas. Si necesitas ejemplos de entrada, pide al candidato una muestra ya anonimizada. La ejecución con originales y la revisión de su salida corresponden al candidato en su equipo.
- No reproduzcas nombres, documentos ni diagnósticos completos en salidas, errores, pruebas publicadas, mensajes de commit o sesiones. No imprimas líneas crudas ante errores de lectura.
- Conserva los registros de IA que el candidato haya revisado en ia/sesiones/sesion-NN-tema.md. Indica las omisiones por privacidad. No inventes conversaciones, pruebas, consultas ni decisiones.

## Criterios del reto

- Distingue evidencia, hipótesis y datos faltantes. Identifica la fuente, la fecha y la zona horaria. No deduzcas la zona de un anexo si no está indicada.
- En la simulación, los cambios de código del bot requieren ticket al RPA Developer. Coordina cualquier reinicio o cambio de infraestructura con la Dirección de Operaciones de Producto.
- Para la parte 4 usa Python 3 y solo su biblioteca estándar. Mantén funciones pequeñas y un único punto de entrada en script.py. Prueba con unittest al menos tres casos, incluido uno que descarte fugas de los tres campos de paciente.
- Al implementar, cubre los cinco resultados del enunciado. Distingue registros visibles y omitidos, días sin ejecución prevista, colas de trabajo y colas de errores. Respeta los umbrales estrictos.
- Respeta los máximos de 10 líneas para README.md y 20 para MEJORA.md. Los tres mensajes de CLIENTE.md admiten 8, 8 y 15 líneas, con otras 3 de justificación para el último. Implementa una única mejora adicional.
- Mantén BITACORA.md durante el trabajo. Separa las acciones del agente de las comprobaciones y decisiones personales del candidato.

## Control de versiones

- Antes de editar, revisa git status. Añade archivos por nombre y revisa git diff --cached antes de confirmar. Nunca fuerces la inclusión de un archivo ignorado.
- Haz commits por cambios significativos. Empieza los del agente con [agente] y explica qué cambió y por qué. No atribuyas trabajo automático al candidato.
- No reescribas la historia, no descartes cambios locales y no publiques en un remoto. Detente si detectas información sensible en el historial y avisa al candidato sin repetir los datos.
- Informa qué verificaste, qué resultado obtuviste y qué queda pendiente. Una ejecución con cero pruebas no valida la solución.
