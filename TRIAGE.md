# Prioridades del turno del 19 de octubre de 2026

**Primero recuperaría Radicación EPS sin duplicar facturas.** El cliente cierra la facturación el miércoles 21. Si quedan cuentas sin radicar, podría tardar un mes más en cobrar.

## Orden de atención

Para asignar la prioridad, tomo en cuenta el nivel contratado, el impacto en el cliente y el tiempo disponible. Este es el orden que propongo según el [diagnóstico](DIAGNOSTICO.md).

| Orden | Robot | Nivel contratado | Prioridad | Motivo |
|---|---|---|---|---|
| 1 | Radicación EPS | Elite | P1 | El robot está detenido. Hay 1.030 mensajes en espera y faltan dos días para el cierre. |
| 2 | Facturación electrónica | Critical | P2 | Un cliente ya acumula 3.200 rechazos por NIT inválido. |
| 3 | Autorizaciones | Elite | P2 | Sigue funcionando, pero pasó de 22 a 44 minutos por ejecución. Hay 268 mensajes en espera. |
| 4 | Informes internos | Standard | P3 | Falló cinco de siete días. Confirmaría si alguna entrega urgente depende del informe. |
| — | Kardex medicamentos | Standard | Sin incidente | Cumplió las cinco ejecuciones previstas. Solo opera de lunes a viernes. |

Entre los dos P2, atendería primero los rechazos de Facturación. Si Autorizaciones deja de procesar o la demora pone en riesgo una entrega, revisaría el orden de inmediato.

## Primeras dos horas en Colombia

| Hora | Qué haría |
|---|---|
| 07:30–07:40 | Confirmaría si la cola sigue sin consumidores, abriría el P1 y alertaría a la Dirección de Operaciones de Producto. |
| 07:40–07:50 | Revisaría la memoria y la conexión a la base de datos. Abriría un ticket al RPA Developer para investigar la caída y los cinco intentos fallidos de recuperación. |
| 07:50–08:00 | A las 07:50 pediría a la Dirección que asigne un responsable. A las 08:00 explicaría el impacto a la coordinadora, confirmaría la hora del cierre y acordaría cuándo volver a informarle. |
| 08:00–08:30 | Con Facturación, compararía las 812 radicaciones reportadas por el robot con los acuses del portal. Dejaría aparte cualquier factura dudosa. |
| 08:30–09:00 | Con autorización de la Dirección, memoria estable y conexión disponible, probaría un lote pequeño de facturas pendientes verificadas. |
| 09:00–09:30 | Informaría al cliente cuántas facturas se confirmaron, cuántas faltan y cuándo recibirá el próximo reporte. Actualizaría el ticket. |

Solo continuaría si cada factura recibe un único acuse y la memoria sigue estable. Si la prueba falla o el robot sigue detenido, pediría a la Dirección activar la contingencia de inmediato.

En paralelo, pediría a Facturación validar el NIT, a infraestructura vigilar la cola de Autorizaciones y al equipo de informes revisar la plantilla. Avisaría a Seguridad dónde aparecen datos de pacientes en el registro, sin copiarlos al ticket.

## Qué evitaría

- Reenviar las 1.842 facturas del lote. Podría duplicar las que el portal ya recibió.
- Borrar mensajes o reintentar los 3.200 rechazos sin corregir el NIT. Podría perder pendientes o repetir el error.
- Reiniciar servicios por mi cuenta o modificar código en producción. Coordinaría los reinicios con la Dirección y los cambios de código con el RPA Developer mediante ticket.

## Guardia de las 03:00

El robot Elite sigue detenido. El plan alternativo falló y llevo 40 minutos sin respuesta de los tres niveles de escalamiento. **Que nadie responda no me autoriza a intervenir la infraestructura por mi cuenta.**

Volvería a llamar por los canales oficiales y contactaría al suplente si lo hay. Mientras tanto, revisaría las métricas y los pendientes en modo de consulta. Mantendría al cliente informado, aunque todavía no tenga una hora de solución.

No repetiría el procedimiento fallido ni iniciaría una radicación manual sin acordar cómo evitar duplicados. Dejaría en el ticket la hora de cada llamada, a quién contacté, el resultado del intento de recuperación, el último acuse, los pendientes y la próxima actualización. Seguiría a cargo hasta que el relevo confirme que recibió el caso.
