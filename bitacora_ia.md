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

## Entradas — Semana 6 (Revisión, seguridad y documentación)

### Entrada 6

- **Fecha:** 2026-11-27
- **Prompt o sugerencia:** «Actúa como revisor de código y seguridad en Python. Revisa `app/citas/agendamiento.py` y `tests/test_agendamiento.py` bajo criterios de control de acceso, validación de entradas, manejo de fechas, reglas E, F, B, S y coherencia con el ADR-001. Separa problemas reales de sospechas.»
- **Decisión:** Aceptada con cambios
- **Por qué:** La IA acertó al señalar la falta de verificación de rol (`H-01`) y el riesgo de comparar `datetime` con y sin `tzinfo` (`H-02`), pero marcó como sospecha una supuesta inyección SQL inexistente y sugirió introducir un ORM que contradice el `ADR-001`. Acepté solo los dos hallazgos reales y descarté los falsos positivos.
- **Verificación:** Inspeccioné manualmente `app/citas/agendamiento.py` línea por línea y probé en consola la comparación entre `datetime` aware y naive confirmando el `TypeError`.
- **Commit relacionado:** `285d2d1` — Corrige validación de entradas y control de acceso por rol en agendar_cita (H-01, H-02)

### Entrada 7

- **Fecha:** 2026-11-27
- **Prompt o sugerencia:** «Genera una función auxiliar `_validar_permiso_agendar(rol_actor: str)` y las validaciones de entrada `_validar_entradas_cita` para `agendar_cita` sin romper la compatibilidad de las 6 pruebas existentes en `tests/test_agendamiento.py`.»
- **Decisión:** Aceptada con cambios
- **Por qué:** La IA propuso validar `isinstance(cliente_id, int)`, pero en Python `bool` hereda de `int` (`isinstance(True, int) == True`), lo que dejaba pasar valores booleanos como IDs válidos. Agregué el rechazo explícito de `bool` antes de comprobar `int`.
- **Verificación:** Creé `tests/test_seguridad_agendamiento.py` con pruebas de abuso para roles no autorizados (`barbero`, `invitado`), booleanos (`cliente_id=True`) y `datetime` con `tzinfo`, verificando que pasen las 9 pruebas (`unittest`).
- **Commit relacionado:** `fbfb52f` — Agrega pruebas de seguridad y abuso de roles/tipos para agendar_cita (H-03)

### Entrada 8

- **Fecha:** 2026-11-27
- **Prompt o sugerencia:** El asistente propuso desactivar todas las reglas `S` (Bandit) en `pyproject.toml` para evitar avisos de `assert` en los archivos de prueba.
- **Decisión:** Rechazada
- **Por qué:** Desactivar todas las reglas `S` globalmente dejaría sin vigilancia de seguridad el código de producción en `app/`. En su lugar, activé `select = ["E", "F", "B", "S"]` globalmente y limité la excepción de `S101` exclusivamente a `"tests/*"` mediante `per-file-ignores`.
- **Verificación:** Revisé `pyproject.toml` y comprobé que las reglas de seguridad permanecen activas para toda la carpeta `app/`.
- **Commit relacionado:** `b8408be` — Configura ruff en pyproject.toml, requirements.txt fijado y .env.example

### Entrada 9

- **Fecha:** 2026-11-27
- **Prompt o sugerencia:** «Redacta docstrings estilo Google (`Args`, `Returns`, `Raises`) para todas las funciones de `app/citas/agendamiento.py` y estructura el `README.md` con las 8 secciones requeridas.»
- **Decisión:** Aceptada
- **Por qué:** Los docstrings describen con precisión qué hace cada función, sus parámetros, su valor de retorno y las excepciones reales (`PermissionError`, `TypeError`, `ValueError`), y el `README.md` cubre las 8 secciones con comandos probados.
- **Verificación:** Comparé cada docstring contra la implementación real en `app/citas/agendamiento.py` y ejecuté los comandos de instalación, ejecución y pruebas del `README.md` verificando su funcionamiento.
- **Commit relacionado:** `revision_y_readme_s6`

## Resumen acumulado (Semanas 5 y 6)

| Decisión | Cantidad |
|---|---|
| Aceptadas | 2 |
| Aceptadas con cambios | 4 |
| Rechazadas | 3 |

## Errores que atraparon las pruebas y la revisión

1. **Semana 5 (caso límite de intervalos):** Las pruebas unitarias atraparon un falso positivo de solapamiento cuando una cita iniciaba exactamente a la hora en que terminaba la anterior (`18:00–18:30` y `18:30–19:00`), corrigiendo `<=`/`>=` por `<`/`>`.
2. **Semana 6 (seguridad y tipos):** La revisión de seguridad detectó la ausencia de control de acceso por rol (`PermissionError` para roles distintos de `cliente` y `admin`) y el caso borde donde `isinstance(True, int)` permitía pasar booleanos como identificadores numéricos.

## Reflexión final

En la Semana 5 el asistente agilizó la implementación inicial y el refactor por funciones auxiliares, mientras que las pruebas escritas primero atraparon errores de frontera en horarios contiguos. En la Semana 6 la segunda revisión con IA ayudó a identificar riesgos de autorización y zonas horarias, pero también generó falsos positivos (inyección SQL inexistente y uso innecesario de ORM) y omitió el caso borde de `bool` como subclase de `int`. En futuros incrementos combinaré siempre reglas estrictas de linter (`E, F, B, S`), pruebas de abuso por rol y verificación manual línea por línea antes de aceptar cambios de seguridad.
