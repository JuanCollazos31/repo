# Bitácora de uso de IA

Proyecto: App de agendamiento de citas para barbería (Estilo & Navaja)
Estudiante: Juan Esteban Collazos
Funcionalidad: HU-01 Agendar una cita seleccionando servicio, barbero, fecha y hora
Asistente usado: Asistente de código IA en el IDE (chat y generación de código)

## Entradas

### Entrada 1

- **Fecha:** 2026-11-27
- **Prompt o sugerencia:** El asistente propuso generar automáticamente tanto las 6 pruebas como la implementación completa de `agendar_cita` en un mismo archivo antes de ejecutar pruebas.
- **Decisión:** Rechazada
- **Por qué:** La metodología de la Semana 5 exige escribir y confirmar las pruebas en rojo en un commit previo antes de implementar el código, para garantizar que las pruebas realmente detectan fallos.
- **Verificación:** Escribí primero `tests/test_agendamiento.py`, ejecuté la suite comprobando que las 6 pruebas fallaran y registré ese estado en el historial Git.
- **Commit relacionado:** `7878f06` — Pruebas de agendamiento de citas HU-01 (en rojo)

### Entrada 2

- **Fecha:** 2026-11-27
- **Prompt o sugerencia:** «Con base en el contrato del README y las pruebas en `tests/test_agendamiento.py`, implementa la función `agendar_cita` en `app/citas/agendamiento.py` usando solo la librería estándar `datetime` y lanzando `ValueError` ante horario inválido o solapamiento.»
- **Decisión:** Aceptada
- **Por qué:** Cumplió exactamente con la firma con tipos, calculó `fecha_hora_fin` con `timedelta(minutes=duracion_min)`, validó citas activas del mismo barbero y respetó el ADR-001 sin agregar dependencias externas.
- **Verificación:** Ejecuté `python -m unittest discover -s tests -v` y pasaron las 6 pruebas automatizadas (2 normales, 2 límite y 2 de error) sin modificar ningún archivo de prueba.
- **Commit relacionado:** `3c8a6b2` — Implementa agendar_cita para HU-01 (pruebas en verde)

### Entrada 3

- **Fecha:** 2026-11-27
- **Prompt o sugerencia:** En un borrador inicial, el asistente sugirió validar el solapamiento comparando `fecha_hora_inicio <= cita["fecha_hora_fin"] and fecha_hora_fin >= cita["fecha_hora_inicio"]`.
- **Decisión:** Aceptada con cambios
- **Por qué:** Usar `<=` y `>=` rechazaba citas adyacentes válidas (por ejemplo, una cita de 18:00 a 18:30 seguida de otra de 18:30 a 19:00), rompiendo el caso límite definido en el contrato. Lo cambié a desigualdad estricta (`<` y `>`).
- **Verificación:** La prueba `test_agendar_cita_limite_contigua_y_cierre_jornada` pasó en verde tras ajustar las comparaciones a `<` y `>`.
- **Commit relacionado:** `3c8a6b2` — Implementa agendar_cita para HU-01 (pruebas en verde)

### Entrada 4

- **Fecha:** 2026-11-27
- **Prompt o sugerencia:** El asistente propuso importar `sqlite3` dentro de `agendar_cita` para abrir una conexión y consultar la tabla `citas` directamente desde la función.
- **Decisión:** Rechazada
- **Por qué:** Contradice el diseño aprobado en el ADR-001 (que usa PostgreSQL en el backend y separa la lógica de dominio del acceso a datos) y habría acoplado la función pura a una base de datos local.
- **Verificación:** Revisé el ADR-001 del documento de diseño de Semana 4 y mantuve `citas_existentes: list[dict]` como entrada pura de la función.
- **Commit relacionado:** `3c8a6b2` — Implementa agendar_cita para HU-01 (pruebas en verde)

### Entrada 5

- **Fecha:** 2026-11-27
- **Prompt o sugerencia:** «Refactoriza `agendar_cita` sin cambiar su firma ni su comportamiento para eliminar números mágicos (9, 19, 6) y separar la validación de horario laboral y la detección de solapamientos en funciones auxiliares claras.»
- **Decisión:** Aceptada con cambios
- **Por qué:** La extracción de `_validar_horario_laboral` y `_existe_solapamiento` y las constantes `HORA_APERTURA` y `HORA_CIERRE` mejoraron mucho la legibilidad; ajusté el nombre de las constantes al español para mantener coherencia con todo el proyecto.
- **Verificación:** Ejecuté la suite de pruebas tras el refactor y confirmé que las 6 pruebas siguieron pasando intactas sin tocar `tests/test_agendamiento.py`.
- **Commit relacionado:** `ed888ec` — Refactoriza agendar_cita: extrae constantes de horario y funciones auxiliares

## Resumen

| Decisión | Cantidad |
|---|---|
| Aceptadas | 1 |
| Aceptadas con cambios | 2 |
| Rechazadas | 2 |

## Errores que atraparon las pruebas

En la primera versión sugerida para el control de cruces, la condición `inicio <= fin_existente and fin >= inicio_existente` falló en la prueba límite `test_agendar_cita_limite_contigua_y_cierre_jornada`, porque rechazaba una cita que iniciaba a las 18:30 justo cuando terminaba la cita anterior de las 18:00–18:30. Gracias a tener esa prueba límite escrita antes de implementar, detecté el error de borde de inmediato y corregí los operadores a `<` y `>`.

## Reflexión final (5 a 8 líneas)

El asistente de código me ayudó más al generar rápidamente la estructura base de la función `agendar_cita` con type hints y al proponer la separación en funciones auxiliares durante la refactorización. El error más relevante que atraparon mis pruebas fue el falso positivo de solapamiento en citas contiguas (18:00–18:30 y 18:30–19:00), además de evitar que se mezclara SQLite dentro de la lógica pura. En la próxima funcionalidad definiré desde el primer prompt los casos borde de intervalos abiertos y las restricciones del ADR para recibir sugerencias más limpias desde el inicio.
