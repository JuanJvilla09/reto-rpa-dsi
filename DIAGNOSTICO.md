# Diagnóstico del turno del 19 de octubre de 2026

**Radicación EPS está detenida.** A las 07:20 de Colombia había 1.030 mensajes listos y ningún consumidor para procesarlos. El cliente reportó tres días sin movimiento y advirtió que perder el cierre del miércoles 21 podría aplazar un mes el cobro de la cartera (anexo C, partes 1 y 4).

El servidor agotó la memoria y el sistema operativo terminó el proceso de radicación. Después fallaron los intentos de reconexión a la base de datos. **Queda por determinar qué provocó el consumo de memoria y qué impidió la reconexión.**

## 1. Línea de tiempo

Todas las fechas son de octubre de 2026. El log A usa UTC. En Colombia se restan cinco horas, lo que cambia la fecha de la ejecución 8841 al viernes 16. El tablero B carece de zona horaria y hora de corte, por lo que se conservan sus fechas originales.

| Fecha y hora de origen | Zona | Fecha y hora en Colombia | Evento e impacto | Evidencia |
|---|---|---|---|---|
| 17, 01:50:02–01:50:11 | UTC | 16, 20:50:02–20:50:11 | El bot inicia la ejecución 8841, se conecta a RabbitMQ y recibe 1.842 facturas. | A, líneas 9–12 |
| 17, 02:14:08–02:22:40 | UTC | 16, 21:14:08–21:22:40 | La memoria de la instancia sube del 91 % al 96 %. El ritmo ya cayó de 38 a 29 facturas/min. | A, líneas 16 y 24–26 |
| 17, 02:24:17–02:29:58 | UTC | 16, 21:24:17–21:29:58 | El portal tarda 8,4 s frente a 1,2 s habituales. El ritmo baja a 11 facturas/min y la memoria llega al 99 %. | A, líneas 27–29 |
| 17, 02:31:14 | UTC | 16, 21:31:14 | El kernel termina el proceso Python por falta de memoria. El trabajador registra la interrupción en el mismo segundo. | A, líneas 30–31 |
| 17, 02:31:15–03:02:50 | UTC | 16, 21:31:15–22:02:50 | El supervisor intenta recuperar el proceso. Desde las 02:31:22 UTC expiran las conexiones a la base de datos. Tras cinco intentos, el bot termina en `FAILED` con 812 facturas radicadas. | A, líneas 32–51 |
| 17–19 | Sin indicar | Sin conversión | Radicación registra tres ejecuciones fallidas consecutivas tras cuatro exitosas. La nota de A informa que el patrón se repitió el 18 y el 19. | B, filas 2–8 y A, líneas 54–55 |
| 19, 07:15 | Colombia | 19, 07:15 | El cliente informa que faltan radicaciones en el portal y advierte del riesgo para el cierre. | C, parte 4 |
| 19, 12:20 | UTC | 19, 07:20 | En `q.radicacion.eps` hay 1.030 mensajes listos, cero sin confirmar y cero consumidores. El más antiguo lleva 2 días y 9 horas en cola. | C, parte 1 |

## 2. Causa raíz del incidente principal

**Caída inicial.** La evidencia más sólida es la intervención del kernel por agotamiento de memoria (OOM) en `ec2-prod-rpa-03`. La instancia llegó a usar 15,9 de 16 GB. El proceso Python que el kernel terminó ocupaba gran parte de esa memoria. Para distinguir una fuga de memoria de un pico asociado al lote o a procesos concurrentes, falta comparar el consumo por proceso con el de ejecuciones exitosas.

**Recuperación fallida.** El primer error visible de conexión a la base de datos aparece ocho segundos después de la terminación del proceso. El extracto muestra 10 errores de este tipo e indica que se omitieron otros 187 (A, líneas 33–48). Los errores se registran durante la recuperación. El primer mensaje informa de una espera de 30 segundos, aunque solo pasaron siete desde el aviso de reinicio. Hay que contrastar los relojes y el inicio de la conexión con los registros de la base antes de inferir cuándo empezó el problema. No hay evidencia suficiente de una caída general de la base de datos.

**Otras explicaciones.** La primera alerta de memoria precede en más de diez minutos al aviso de lentitud del portal. La latencia pudo agravar la demora, pero el log atribuye la terminación al agotamiento de memoria. RabbitMQ entregó el lote y otras colas mantenían consumidores al corte. La ausencia de consumidores en radicación es compatible con el bot detenido y por sí sola no prueba una caída del broker.

## 3. Incidentes relacionados e independientes

| Hallazgo | Relación con el incidente principal | Evidencia y alcance |
|---|---|---|
| Radicación EPS (Elite) | La interrupción, los intentos fallidos de recuperación y el trabajo pendiente forman una misma secuencia. | A registra 812 de 1.842 radicadas. El saldo coincide en cantidad con la cola de trabajo de C. El reclamo confirma el impacto percibido. Hay que conciliar las facturas antes de reintentar. |
| Facturación electrónica (Critical) | Incidente independiente de validación, anterior al agotamiento de memoria. | Desde el 15, B registra un fallo diario de 12 ejecuciones. C, partes 1 y 2, registra 3.200 mensajes de un cliente en la cola de errores (DLQ), todos con `BUSINESS_RULE_INVALID_NIT`. La cola de trabajo tiene 14 listos y dos consumidores. Los rechazos se cuentan por mensaje y los fallos del tablero por ejecución. |
| Informes internos (Standard) | Incidente independiente con indicios de una plantilla ausente. | B registra cinco fallos en siete días, el primero el 14. En C, parte 3, los tres mensajes examinados de los 18 en la DLQ indican que falta `resumen_v2`. Falta revisar los otros 15 antes de atribuirles la misma causa. |
| Autorizaciones (Elite) | La degradación y las fallas de radicación coinciden en las fechas de B. La relación con radicación sigue abierta. | B muestra mayor duración y C, parte 1, muestra trabajo en espera. Falta confirmar si ambos bots comparten instancia o dependencias. |
| Datos sensibles en el log | Hallazgo de privacidad independiente de la caída. | A, líneas 19 y 21, contiene datos de pacientes en registros de depuración. Corresponde avisar a Seguridad, revisar accesos y solicitar enmascaramiento sin adjuntar los datos al ticket. |

## 4. Señales engañosas

- **Kardex muestra 0 % el fin de semana.** El 17 y el 18 fueron sábado y domingo. El bot opera de lunes a viernes y B registra cero ejecuciones esperadas y cero errores ambos días. Completó las cinco ejecuciones previstas de la semana. Esos dos días corresponden a «sin programación» (B, filas 23–29 y C, parte 5).
- **Autorizaciones muestra 100 % pese a la demora.** Completó 42 de 42 ejecuciones según B. La duración media pasó de 22 minutos entre el 13 y el 16 a 38, 41 y 44 minutos los días 17, 18 y 19. Al corte había 268 mensajes listos, cuatro sin confirmar y dos consumidores. El mensaje más antiguo llevaba 72 minutos en espera. Hay riesgo de retraso incluso con ejecuciones exitosas (B, filas 30–36 y C, parte 1).

## 5. Comprobaciones y límites

| Hipótesis | Cómo se comprobó | Resultado y límite |
|---|---|---|
| La base de datos provocó la caída inicial. | Se ordenaron las alertas de memoria, la terminación del proceso y el primer error de conexión de A. | El kernel registró el agotamiento de memoria a las 02:31:14 UTC y el bot informó el primer error de conexión a las 02:31:22 UTC. La evidencia atribuye la terminación a la falta de memoria. Se desconoce el estado previo de la base. |
| La cola contiene el saldo del lote interrumpido. | Se restaron las radicadas del lote de A y se comparó el resultado con C, parte 1. | 1.842 − 812 = 1.030 pendientes (55,92 %). La coincidencia numérica no identifica mensajes únicos ni descarta duplicados o nuevas entradas. |
| Autorizaciones duplicó su duración habitual. | Se comparó el promedio de los cuatro primeros días de B con el del 19. Hubo seis ejecuciones diarias. | (22 + 21 + 23 + 22) / 4 = 22 min. El día 19 alcanzó 44 min, un aumento del 100 %. Un único corte de cola no permite medir su crecimiento. |

### Información que falta para cerrar el diagnóstico

- **Dirección de Operaciones de Producto e infraestructura.** Solicitar memoria por proceso, carga concurrente y métricas de red y conexiones de base de datos durante la caída y los reintentos. Confirmar dónde corre Autorizaciones y comparar la entrada y salida de su cola. Coordinar con la Dirección cualquier reinicio o cambio de capacidad.
- **RPA Developer, mediante ticket.** Comparar tamaño de lote y memoria por factura con ejecuciones sanas. Revisar la liberación de recursos, el manejo de reconexiones y cómo evita el bot radicar dos veces la misma factura.
- **Operación y responsable de facturación.** Antes de cualquier reproceso, conciliar en un entorno autorizado los acuses del portal, las confirmaciones del bot y los mensajes pendientes. Validar por separado el origen del NIT rechazado.
- **Responsable del tablero.** Confirmar la zona horaria, la hora de corte del día 19 y la relación entre la programación de las 02:00 y el inicio de las 01:50 UTC. Sin esos datos no se puede asegurar que todos los totales diarios de B ya estuvieran disponibles a las 07:20 de Colombia.
