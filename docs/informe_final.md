# Informe final del proyecto integrador

**Proyecto:** App de agendamiento de citas para la barbería Estilo & Navaja  
**Estudiante:** Juan Esteban Collazos  
**Repositorio:** https://github.com/[tu-usuario]/[tu-repositorio]  
**Fecha:** 2026-11-30


## 1. Resumen

En una barbería pequeña de Neiva con 3 barberos, las citas se agendan por WhatsApp y en un cuaderno, y dos clientes terminan reservando al mismo barbero a la misma hora. Diseñé una app web de citas con arquitectura de monolito modular y PostgreSQL (ADR-001) e implementé el núcleo de la reserva: la función `agendar_cita`, que valida el horario de lunes a sábado de 09:00 a 19:00, impide cruces entre citas activas del mismo barbero y controla el rol de quien reserva. Usé IA en propuesta, requisitos, diseño, código y revisión de seguridad. La verificación principal: 9 pruebas automatizadas que pasan (6 se escribieron primero y fallaron en rojo antes de implementar), 94 % de cobertura de líneas del módulo y 4 casos en los que rechacé o corregí lo que propuso la IA. Lo que no alcanzó: persistencia, API, interfaz, pipeline de integración continua y los documentos de pruebas y operación (sección 5).


## 2. Problema y usuario

La barbería Estilo & Navaja tiene 3 barberos. Las citas llegan por WhatsApp y se anotan en un cuaderno, por lo que nadie ve la agenda completa y los cruces se descubren cuando llegan los clientes. Los usuarios son el **cliente** (consulta horarios, agenda y cancela), el **barbero** (consulta su agenda del día) y el **administrador** (gestiona servicios, ve la agenda general y audita). Del documento de diseño (sección 1), que recoge lo dicho por el cliente en la entrevista del módulo 2:

- «A veces el sábado a las tres de la tarde ya hay dos personas citadas con el mismo barbero»
- «Que no se caiga en plena hora pico del sábado y que cargue rápido»
- «Tampoco quiero que se cuelen datos de clientes sin permiso ni que cualquiera borre citas sin dejar rastro»

Evidencia: propuesta del módulo 1 (`docs/Collazos_JuanEsteban_S2_Propuesta.docx`) y requisitos del módulo 2 (`docs/Collazos_JuanEsteban_S3_Requisitos.docx`: necesidades N-01 a N-08, historias HU-01 a HU-09 y requisitos no funcionales RNF-01 a RNF-04).


## 3. La IA en el ciclo de vida

| Módulo y fase | Qué hice con IA | Herramienta | Evidencia | Cómo verifiqué |
|---|---|---|---|---|
| 1. Fundamentos | Definí el problema y probé 10 prompts sobre tareas de la barbería (cálculo de totales, historias, modelo de datos, revisión de código, endpoints). | ChatGPT | `docs/Collazos_JuanEsteban_S2_Propuesta.docx`, `docs/Collazos_JuanEsteban_S2_Banco.docx` | Revisé cuentas, fechas y código línea por línea; en 5 prompts muestro la iteración y la nueva calidad. |
| 2. Requisitos | Convertí la entrevista en necesidades, historias HU-01 a HU-09 con criterios de aceptación y RNF-01 a RNF-04. | Chatbot de IA | `docs/Collazos_JuanEsteban_S3_Requisitos.docx` y su bitácora | Contraste de cada historia con la cita de origen y revisión de defectos (bitácora de la S3). |
| 3. Diseño | Alternativas de arquitectura, diagramas C4 en Mermaid y modelo de datos. | Asistente IA (LLM) | `docs/Collazos_JuanEsteban_S4_Diseno.docx` (§2 a §7, ADR-001) | Contraste con N-01 a N-08, RNF-01 a RNF-04, presupuesto y equipo de 1 persona; matriz ponderada (A 90, B 70, C 75). |
| 4. Código | Borrador de `agendar_cita`, refactor por funciones auxiliares, validaciones y docstrings. | Asistente de código en el IDE | `app/citas/agendamiento.py`, `bitacora_ia.md` (9 entradas), commits `3c8a6b2`, `ed888ec`, `285d2d1` | Ejecución de la suite tras cada cambio y lectura línea por línea. |
| 5. Pruebas | Las pruebas las escribí yo primero; la IA propuso generarlas junto con el código y lo rechacé. Usé IA para proponer validaciones que luego probé con casos de abuso. | Asistente de código en el IDE | `tests/test_agendamiento.py` (6), `tests/test_seguridad_agendamiento.py` (3); commits `7878f06` (rojo), `3c8a6b2` (verde), `fbfb52f` | Prueba en rojo, luego en verde; cobertura de líneas 94 % (77 de 82). |
| 6. Operación y calidad | Configuración del linter con reglas de seguridad y revisión de código y seguridad con IA. La IA propuso apagar las reglas `S` y lo rechacé. | Asistente de código en el IDE | `pyproject.toml`, `requirements.txt`, `.env.example`, `revision_seguridad.md`, commit `b8408be` | Revisión de la configuración y `pip-audit` sobre las dependencias fijadas, según `revision_seguridad.md`. Pipeline, Dockerfile y plan de operación: pendientes (sección 5). |


## 4. Verificación: lo que la IA hizo mal y cómo lo encontré


### Caso 1: la IA sobredimensionó la arquitectura

- **Fase:** diseño
- **Qué propuso la IA:** microservicios con colas y mensajería externa, una pasarela de pagos en los diagramas C4 y una caché distribuida.
- **Qué estaba mal:** contradice el alcance (la primera versión no incluye pagos), el presupuesto bajo y el equipo de una sola persona.
- **Cómo lo detecté:** contrasté cada elemento con los requisitos y los atributos de calidad; en la matriz ponderada el monolito modular suma 90, serverless 75 y microservicios 70.
- **Qué hice:** adopté el monolito modular con PostgreSQL (ADR-001), quité la pasarela, la caché y el broker. Evidencia: `docs/Collazos_JuanEsteban_S4_Diseno.docx`, secciones 2 a 4. Este caso es un documento y no un cambio de código, así que no tiene commit propio.


### Caso 2: el solapamiento rechazaba citas contiguas

- **Fase:** código y pruebas
- **Qué propuso la IA:** validar el cruce con `fecha_hora_inicio <= cita["fecha_hora_fin"] and fecha_hora_fin >= cita["fecha_hora_inicio"]`.
- **Qué estaba mal:** `<=` y `>=` tratan como cruce una cita de 18:00 a 18:30 seguida de otra de 18:30 a 19:00, que es válida.
- **Cómo lo detecté:** la prueba de borde `test_agendar_cita_limite_contigua_y_cierre_jornada` (cita que empieza justo cuando termina otra y termina a las 19:00).
- **Qué hice:** cambié a desigualdad estricta (`<` y `>`) antes de confirmar la implementación. Commits: pruebas en rojo `7878f06` (6 errores) y versión corregida `3c8a6b2` (6 pruebas en verde).


### Caso 3: la revisión de seguridad con IA acertó, falló y omitió

- **Fase:** código, revisión de seguridad
- **Qué propuso la IA:** cuatro hallazgos: falta de control de rol, riesgo de comparar `datetime` con y sin zona horaria, una supuesta inyección SQL y cambiar la lista por un ORM.
- **Qué estaba mal:** dos eran falsos positivos (no hay SQL en una función pura y el ORM contradice el ADR-001). Además omitió que `isinstance(True, int)` es verdadero.
- **Cómo lo detecté:** leí `agendamiento.py` línea por línea y probé en consola. Al repetir la prueba sobre el commit `3c8a6b2`, `cliente_id=True` devuelve una cita válida y comparar un `datetime` con zona contra uno sin zona lanza `TypeError`. En el estado final, `cliente_id=True` lanza `TypeError` y el rol `invitado` lanza `PermissionError`.
- **Qué hice:** acepté solo los dos hallazgos reales (H-01 y H-02), agregué el rechazo explícito de `bool` y 3 pruebas de abuso. Commits: `285d2d1` (corrección) y `fbfb52f` (pruebas). Detalle en `revision_seguridad.md`.


### Caso 4: la IA propuso apagar el análisis de seguridad

- **Fase:** operación y calidad (configuración del linter)
- **Qué propuso la IA:** desactivar todas las reglas `S` (Bandit) en `pyproject.toml` para eliminar avisos de `assert` en las pruebas.
- **Qué estaba mal:** dejaría sin vigilancia de seguridad el código de producción en `app/`.
- **Cómo lo detecté:** revisé el efecto de la configuración antes de aceptarla.
- **Qué hice:** activé `E`, `F`, `B` y `S` en todo el proyecto y limité `S101` a `tests/*` con `per-file-ignores`. Commit: `b8408be`.


## 5. Estado final del sistema

- **Arquitectura:** monolito modular web con PostgreSQL y API REST de 6 rutas (disponibilidad, citas, servicios y auditoría), definida en `docs/Collazos_JuanEsteban_S4_Diseno.docx` (ADR-001 y diagramas C4). De eso está implementado el núcleo de dominio en Python estándar; la API, la base de datos y la interfaz no.
- **Funcionalidades terminadas:** HU-01, agendar una cita, como lógica de dominio: horario de lunes a sábado de 09:00 a 19:00, sin cruces con el mismo barbero, citas canceladas liberan el espacio y solo los roles `cliente` y `admin` pueden reservar (parte del control de acceso de HU-09). Las historias HU-02 a HU-08 y la auditoría de HU-09 están pendientes.
- **Pruebas:** 9 pruebas con `unittest` (6 funcionales y 3 de abuso), todas pasan al ejecutarlas el 2026-11-30 con `python -m unittest discover -s tests -v`. Cobertura de líneas de `agendamiento.py`: 94 % (77 de 82 líneas), medida con el módulo `trace` de la biblioteca estándar. Las 5 líneas no cubiertas son ramas de validación (tipo de `fecha_hora_inicio`, tipo de `citas_existentes`, identificadores o duración menores o iguales a cero, y cita que cruza de día). **No hay ejecución de pipeline que enlazar:** el repositorio aún no tiene `.github/workflows`.
- **Pendientes:** persistencia en PostgreSQL, autenticación con hash (`bcrypt` o `Argon2`, RNF-03), API, interfaz web, auditoría (HU-09), Dockerfile y pipeline de integración continua, plan de pruebas, guía de despliegue y plan de operación, y medir RNF-01 (menos de 1.5 s con 30 usuarios) y RNF-04 (disponibilidad de 99.5 %). El alcance de los incrementos de las semanas 5 y 6 fue la lógica pura de HU-01; el resto no alcanzó.


## 6. Reflexión ética y legal

| Principio | Decisión en mi proyecto | Evidencia |
|---|---|---|
| Datos personales (Ley 1581 de 2012) | El sistema guardará nombre y teléfono de clientes y barberos y el hash de contraseña (modelo `Usuario`). Esos datos están en el diseño, pero el núcleo implementado solo recibe identificadores numéricos y las pruebas usan identificadores y datos ficticios. `.env` está en `.gitignore` y `.env.example` solo tiene marcadores. Pendiente antes de producción: aviso de privacidad y autorización del titular para tratar sus datos. | `docs/Collazos_JuanEsteban_S4_Diseno.docx` §5; `app/citas/agendamiento.py`; `tests/`; `.gitignore`, `.env.example` |
| Sesgo | El sistema no usa un modelo de IA al ejecutarse: la disponibilidad es una regla determinista y igual para todos los clientes. El riesgo está en el desarrollo: casos de prueba generados por IA pueden no cubrir situaciones reales, por eso agregué pruebas de borde y de abuso escritas por mí y verificadas en rojo y en verde. Un riesgo de exclusión es que la app web deja fuera a quien no tiene internet; por eso no se elimina el canal de WhatsApp en la primera versión. | `tests/test_agendamiento.py`, `tests/test_seguridad_agendamiento.py`; ADR-001 |
| Transparencia | El cliente final no interactúa con IA. El uso de IA en el desarrollo está declarado en cada fase: cada intervención tiene su decisión (aceptada, aceptada con cambios o rechazada) y su verificación. | `bitacora_ia.md`; `README.md` §7 |
| Responsabilidad | Respondo yo por el código. De las 9 intervenciones de la bitácora, 3 las rechacé y 4 las acepté con cambios; ninguna se integró sin ejecutar las pruebas. El control de acceso solo permite los roles `cliente` y `admin`. | `bitacora_ia.md` (resumen acumulado); commits `285d2d1`, `fbfb52f` |
| Propiedad intelectual y política de uso | Declaré la asistencia de IA en la bitácora y el README, fijé las versiones de las dependencias de desarrollo y no pegué datos reales en los prompts (uso datos ficticios como «Cliente A» y marcadores como `<TOKEN>`). Pendiente: confirmar la licencia final, porque el README dice «Uso académico / MIT». | `bitacora_ia.md`; `requirements.txt`; `README.md` §8; `docs/Collazos_JuanEsteban_S2_Banco.docx` |

**Dilema principal.** El asistente propuso desactivar todas las reglas de seguridad del linter para que desaparecieran avisos en las pruebas. Era la salida rápida, pero habría dejado el código de producción sin vigilancia y el aviso solo molestaba en los `assert` de `tests/`. Lo resolví con una excepción mínima: `S101` ignorada solo en `tests/*` y las demás reglas activas en todo el proyecto (commit `b8408be`). Antes de producción, el segundo dilema será el tratamiento de los datos de los clientes: no se pondrá en línea sin aviso de privacidad ni autorización de los titulares.


## 7. Aprendizajes

Ahora sé escribir las pruebas primero y confirmarlas en rojo, usar el linter con reglas de seguridad y revisar código línea por línea con una lista de verificación. Confié de más en la revisión de seguridad con IA: aportó dos hallazgos reales, pero señaló una inyección SQL que no existía, sugirió un ORM fuera del diseño y no vio que `True` pasa como entero. La IA agilizó la implementación inicial y el refactor; las pruebas de borde y la lectura del código fueron lo que atrapó los errores. La próxima vez crearía el pipeline de integración continua y medería la cobertura con `coverage.py` desde el primer commit, y avanzaría la API y la persistencia en incrementos más pequeños para tener más historias terminadas.


## 8. Anexos

- Bitácora de uso de IA: `bitacora_ia.md` (semanas 5 y 6); las fichas de prompts de las semanas 2 a 4 están en `docs/Collazos_JuanEsteban_S2_Banco.docx`, `docs/Collazos_JuanEsteban_S3_Requisitos.docx` y `docs/Collazos_JuanEsteban_S4_Diseno.docx`.
- Documentos de cada módulo: `docs/Collazos_JuanEsteban_S2_Propuesta.docx`, `docs/Collazos_JuanEsteban_S3_Requisitos.docx`, `docs/Collazos_JuanEsteban_S4_Diseno.docx` (diseño y ADR-001), `revision_seguridad.md` (revisión de código).
- Uso de IA en este informe y en las diapositivas: se usó un asistente de IA (Claude) para organizar el borrador a partir de los documentos y del historial de Git del repositorio, y para repetir las ejecuciones de pruebas y la medición de cobertura citadas en las secciones 4 y 5. Revisé el contenido y respondo por él.
