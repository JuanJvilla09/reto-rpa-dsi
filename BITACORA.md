# Bitácora de trabajo con IA

## Preparación local

- Herramienta empleada. ChatGPT para interpretar el reto y Codex como agente con acceso al espacio local para preparar el repositorio.
- Trabajo delegado. Organizar las carpetas, preparar documentos de trabajo, definir exclusiones y redactar la guía de ejecución. El analizador sigue pendiente.
- Comprobación del agente. Se revisaron las reglas de exclusión con git check-ignore y rutas de ejemplo. El repositorio se inicializó en main sin un remoto.
- Tratamiento inicial de los datos. El documento compartido con la IA incluía los anexos con datos sintéticos de pacientes sin enmascarar. Ese archivo no se copió al repositorio. Para las siguientes etapas se usarán ejemplos ficticios o muestras previamente anonimizadas.
- Verificación personal del candidato y decisiones propias pendientes de registrar.

## Registro de cada etapa

Repite este apartado por cada tarea y sustituye las indicaciones con hechos comprobables.

- Fecha, herramienta, modalidad y referencia a la sesión revisada.
- Qué delegué y cómo dividí el trabajo.
- Cómo comprobé el resultado y qué evidencia obtuve.
- Qué salió mal, cómo lo detecté y cómo lo corregí, si ocurrió.
- Qué decidí personalmente y qué quedó fuera por tiempo.
- Cómo protegí la información antes de compartirla.

## Tres reglas

1. [Qué delegaría a un agente.]
2. [Qué nunca delegaría.]
3. [Qué verificaría antes de actuar en producción.]

## Parte 1 — Diagnóstico del turno del 19 de octubre de 2026

- Codex redactó `DIAGNOSTICO.md` a partir del análisis previo de los anexos A, B y C en esta conversación. Separó la causa de la caída de los fallos de recuperación y señaló qué hipótesis siguen abiertas.
- El agente verificó con Python la conversión de UTC a Bogotá, los días de la semana, el saldo del lote y la variación de duración de Autorizaciones. El saldo coincide en cantidad con la cola. Falta conciliar los registros individuales.
- Privacidad. En una etapa posterior a la preparación inicial, el agente extrajo los anexos originales en la carpeta local ignorada por Git y los consultó durante el análisis previo. El diagnóstico usa cifras y referencias sin transcribir datos de pacientes. No se incorporaron anexos al control de versiones.
- Quedan pendientes la revisión del candidato, sus propias comprobaciones y el registro de la sesión depurada que apruebe. No se realizaron acciones en producción.

El candidato confirmó que el comportamiento descrito para los cinco robots coincide con su lectura y propuso una tabla de resumen. Codex incorporó la tabla y simplificó la redacción. En Informes internos se precisó que solo se revisaron tres de los 18 mensajes.
