# Diagnóstico del turno del lunes 19 de octubre de 2026

A las 7:15 a. m., el cliente avisó que llevaba tres días sin ver nuevas radicaciones en el portal de la EPS. El cierre de facturación es el miércoles 21. Si las cuentas quedan por fuera, el cobro podría retrasarse un mes (anexo C, parte 4).

Cinco minutos después, la cola de radicación tenía 1.030 mensajes pendientes y ningún robot conectado para procesarlos. Ese es el problema más urgente del turno.

| Robot | ¿Qué sucedió? | Estado |
|---|---|---|
| Radicación EPS | El servidor se quedó sin memoria y el robot se detuvo. Quedaron 1.030 facturas pendientes del lote. | 🔴 Crítico |
| Facturación electrónica | Se acumularon 3.200 mensajes rechazados por un NIT inválido. Todos corresponden al mismo cliente. | 🔴 Grave |
| Autorizaciones | Completó todas las ejecuciones, pero su tiempo promedio pasó de 22 a 44 minutos. | 🟠 En riesgo |
| Informes internos | Falló cinco de los últimos siete días. En los tres casos revisados, el robot no encontró la plantilla del informe. | 🟠 Afectado |
| Kardex medicamentos | El fin de semana no tenía ejecuciones programadas. Cumplió las cinco previstas entre semana. | 🟢 Normal |

## 1. ¿Cuándo se detuvo Radicación EPS?

En Colombia, el robot se detuvo **el viernes 16 a las 9:31 p. m.** El registro del anexo A marca el sábado 17 porque usa UTC, cinco horas por delante de Colombia. La siguiente secuencia corresponde a la ejecución 8841.

| 17 de octubre (UTC) | 16 de octubre (Colombia) | Qué pasó | Anexo A |
|---|---|---|---|
| 01:50:02–01:50:11 | 20:50:02–20:50:11 | El robot se conectó a RabbitMQ y recibió 1.842 facturas. | Líneas 9–12 |
| 02:14:08–02:22:40 | 21:14:08–21:22:40 | El uso de memoria subió del 91 % al 96 %. El ritmo bajó de 38 a 29 facturas por minuto. | Líneas 16 y 24–26 |
| 02:24:17–02:29:58 | 21:24:17–21:29:58 | El portal tardó 8,4 segundos en responder frente a los 1,2 habituales. El robot bajó a 11 facturas por minuto y la memoria llegó al 99 %. | Líneas 27–29 |
| 02:31:14 | 21:31:14 | El sistema operativo cerró el proceso de Python por falta de memoria. | Líneas 30–31 |
| 02:31:15–03:02:50 | 21:31:15–22:02:50 | El supervisor intentó reiniciar el robot cinco veces. Las conexiones a la base de datos agotaron el tiempo de espera. La ejecución terminó en `FAILED` con 812 facturas radicadas. | Líneas 32–51 |

El tablero muestra cuatro días exitosos y tres fallos seguidos del 17 al 19. La nota del registro confirma que el problema se repitió el 18 y el 19 (B, filas 2–8 y A, líneas 54–55). El tablero no indica zona horaria ni hora de corte, así que se conservan sus fechas tal como aparecen.

## 2. ¿Por qué se cayó y por qué no volvió a funcionar?

**El servidor agotó la memoria.** En `ec2-prod-rpa-03` estaban en uso 15,9 de los 16 GB de RAM. El sistema operativo registró que terminó el proceso de Python por falta de memoria (OOM). En ese mismo segundo, el robot informó que se había interrumpido la ejecución.

La primera alerta de memoria apareció diez minutos antes del aviso de lentitud del portal. El portal pudo retrasar el trabajo, pero el registro identifica la falta de memoria como la causa directa de la caída. Queda por aclarar si el robot retenía memoria, si influyó el tamaño del lote o si había otros procesos consumiendo recursos.

**Los errores de conexión complicaron la recuperación.** Hay 10 errores de conexión visibles y una nota sobre otros 187 omitidos (A, líneas 33–48). El primero aparece a las 02:31:22 UTC, ocho segundos después de la caída, y reporta una espera de 30 segundos. Esa espera supera los siete segundos transcurridos desde el aviso de reinicio. Conviene comparar los relojes del servidor y de la base de datos antes de concluir cuándo empezó el problema.

## 3. ¿Qué problemas están relacionados?

**Radicación EPS (Elite).** De las 1.842 facturas recibidas, el robot alcanzó a radicar 812. El saldo coincide con los 1.030 mensajes que seguían en la cola de trabajo el lunes a las 07:20 de Colombia (12:20 UTC). El más antiguo llevaba 2 días y 9 horas en espera. Otras colas tenían consumidores activos, lo que hace menos probable una caída general de RabbitMQ al momento del corte (C, parte 1).

Dos problemas ya venían de días anteriores y conviene investigarlos por separado.

- **Facturación electrónica (Critical).** Desde el 15 de octubre falla una de las doce ejecuciones diarias. La cola de trabajo tenía 14 mensajes listos y dos consumidores. Los 3.200 rechazos por `BUSINESS_RULE_INVALID_NIT` estaban en la cola de errores (DLQ). Una sola ejecución puede procesar muchas facturas, de ahí la diferencia entre el número de fallos y el de mensajes rechazados (B, filas 9–15 y C, partes 1 y 2).
- **Informes internos (Standard).** El primer fallo fue el 14. En tres de los 18 mensajes de la cola de errores se indica que falta la plantilla `resumen_v2`. Queda por revisar si los otros 15 tienen la misma causa (B, filas 16–22 y C, parte 3).

**Privacidad.** El registro de depuración incluye datos de pacientes (A, líneas 19 y 21). Corresponde avisar a Seguridad, revisar quién tiene acceso y pedir que se oculten esos datos. Para reportarlo basta con indicar dónde aparecen, sin copiarlos en el ticket.

## 4. ¿Qué se puede pasar por alto en el tablero?

**El 0 % de Kardex es una falsa alarma.** El 17 y el 18 fueron sábado y domingo. Kardex corre de lunes a viernes y ambos días figuran con cero ejecuciones esperadas y cero errores. En el tablero sería más claro mostrar «Sin programación» (B, filas 23–29 y C, parte 5).

**El 100 % de Autorizaciones oculta una demora.** El robot completó las 42 ejecuciones, aunque tardó 38, 41 y 44 minutos en promedio los días 17, 18 y 19. Al corte había dos consumidores activos, 268 mensajes listos y cuatro sin confirmar. El más antiguo llevaba 72 minutos en espera (B, filas 30–36 y C, parte 1).

La demora empezó el mismo día en que el tablero registró el primer fallo de Radicación EPS. Antes de relacionar ambos incidentes conviene confirmar si los dos robots Elite comparten servidor o algún servicio.

## 5. ¿Cómo se comprobaron los hallazgos?

| Pregunta | Comprobación | Conclusión |
|---|---|---|
| ¿La base de datos provocó la caída? | Se comparó la hora en que el sistema cerró Python con la del primer error de conexión (A). | El sistema atribuyó el cierre a la falta de memoria. Los errores posteriores no bastan para afirmar que se cayó toda la base de datos. |
| ¿Quedaron en cola las mismas facturas del lote? | Se comparó el saldo de A con la cola de C. Quedaron 1.842 − 812 = 1.030 facturas, el 55,92 % del lote. | Las cantidades coinciden. Antes de reprocesar, hay que cotejar cada mensaje con las confirmaciones del portal para evitar duplicados. |
| ¿Autorizaciones tarda el doble? | Del 13 al 16 hubo seis ejecuciones diarias. El promedio fue (22 + 21 + 23 + 22) / 4 = 22 minutos. El 19 llegó a 44 (B). | La duración se duplicó. Para saber si la cola sigue creciendo hay que comparar varios cortes. |

### Qué falta confirmar y con quién

- **Dirección de Operaciones de Producto e infraestructura.** Revisar el consumo por proceso, los registros de conexión y si ambos robots comparten recursos. Coordinar con la Dirección cualquier reinicio o cambio de capacidad.
- **RPA Developer.** Abrir un ticket para comparar el uso de memoria con el de lotes exitosos y revisar cómo se reconecta el robot y cómo evita radicar dos veces la misma factura.
- **Operación y facturación.** Conciliar los pendientes con los acuses del portal y revisar por separado de dónde viene el NIT rechazado.
- **Responsable del tablero.** Confirmar la zona horaria y el corte del día 19. También aclarar cómo se relaciona el horario programado de las 02:00 con el inicio registrado a las 01:50 UTC.
