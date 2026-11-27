# Informe de revisión de código y seguridad

Proyecto: App de agendamiento de citas para barbería (Estilo & Navaja)
Estudiante: Juan Esteban Collazos
Fecha: 2026-11-27
Commit revisado: `5ec5841`

## 1. Herramientas y criterios

- **Linter:** `ruff` (`0.7.4`) configurado en `pyproject.toml` con las reglas `E` (estilo pycodestyle), `F` (errores Pyflakes), `B` (errores probables flake8-bugbear) y `S` (seguridad flake8-bandit).
- **Auditoría de dependencias:** `pip-audit` ejecutado sobre `requirements.txt` — resultado: sin vulnerabilidades conocidas en dependencias de desarrollo (`ruff==0.7.4`, `pip-audit==2.7.3`); el código productivo usa únicamente la librería estándar de Python.
- **Lista de revisión:** lista de verificación de la Semana 6 (corrección y pruebas, diseño y legibilidad, y seguridad).
- **Revisión con IA:** asistente de código IA con el prompt de revisión estructurado de la Semana 6 (ver sección 3).

### Puntos de seguridad revisados

| Punto | ¿Aplica? | Resultado |
|---|---|---|
| Inyección (consultas con parámetros) | No aplica directamente en este módulo porque `agendar_cita` opera como lógica de dominio pura sobre estructuras en memoria sin conexión SQL; cuando se conecte a PostgreSQL según `ADR-001`, se usarán consultas parametrizadas. | Sin hallazgos de inyección SQL; se añadió validación estricta de tipos (`H-02`) para rechazar cadenas maliciosas en identificadores. |
| Secretos (código, historial, .gitignore, .env.example) | Sí aplica a todo el repositorio. | Sin secretos en el código ni en los commits del historial; `.env` está incluido en `.gitignore` y se creó `.env.example` con marcadores ficticios (`b8408be`). |
| Contraseñas (scrypt, bcrypt o argon2 con sal) | No aplica al módulo actual (`agendar_cita` no gestiona registro ni inicio de sesión); queda definido en `RNF-03` usar `bcrypt`/`Argon2` al implementar autenticación. | Sin hallazgos en el incremento actual. |
| Control de acceso (rol verificado y prueba de abuso) | Sí aplica: solo los roles `cliente` y `admin` pueden agendar citas (`HU-01`, `N-07`). | Corregido (`H-01`): se incorporó `_validar_permiso_agendar(rol_actor)` y se agregaron pruebas de abuso en `tests/test_seguridad_agendamiento.py` (`fbfb52f`). |
| Dependencias (existen, necesarias, versión fijada, pip-audit) | Sí aplica al entorno del proyecto. | Todas las herramientas tienen versión exacta fijada en `requirements.txt` (`b8408be`), sin paquetes innecesarios ni vulnerabilidades reportadas. |

## 2. Tabla de hallazgos

| Id | Archivo y línea | Problema | Categoría (OWASP o tipo) | Severidad | Corrección | Commit |
|---|---|---|---|---|---|---|
| H-01 | `app/citas/agendamiento.py:32` | La función `agendar_cita` no verificaba el rol del usuario que ejecuta la reserva, permitiendo que un actor no autorizado invocara la operación. | A01 Pérdida de control de acceso | Alta | Se añadió `_validar_permiso_agendar(rol_actor)` restringiendo el agendamiento a `cliente` y `admin` con excepción `PermissionError` y pruebas de abuso. | `285d2d1` / `fbfb52f` |
| H-02 | `app/citas/agendamiento.py:39` | Faltaba validación explícita de tipos de entrada (p. ej., `bool` evaluándose como `int` en Python o cadenas en IDs) y mezcla de `datetime` con y sin zona horaria (`tzinfo`). | Validación de entradas / Posible error | Media | Se creó `_validar_entradas_cita` verificando tipos exactos (`int` no `bool`, `datetime` naive y `list`) y se agregaron pruebas unitarias. | `285d2d1` / `fbfb52f` |
| H-03 | `app/citas/agendamiento.py:1` | Faltaban docstrings detallados (descripción, `Args`, `Returns`, `Raises`) en las funciones principales y auxiliares del módulo. | Mantenibilidad y documentación | Baja | Se documentaron el módulo y todas sus funciones siguiendo el formato estándar de docstrings. | `285d2d1` |
| H-04 | `pyproject.toml:1` | No existía configuración centralizada del linter con reglas de seguridad (`S`) ni plantilla `.env.example` en la raíz del repositorio. | Configuración segura | Baja | Se agregaron `pyproject.toml`, `requirements.txt` con versiones fijadas y `.env.example`. | `b8408be` |

### Avisos del linter no corregidos

| Regla | Archivo y línea | Por qué se mantiene |
|---|---|---|
| `S101` | `tests/test_agendamiento.py` y `tests/test_seguridad_agendamiento.py` | El uso de aserciones es el mecanismo estándar de verificación en suites de pruebas automatizadas y no afecta el código de producción (`per-file-ignores` en `pyproject.toml`). |

## 3. Revisión con IA

**Prompt usado:** «Actúa como revisor de código y seguridad en Python. Revisa `app/citas/agendamiento.py` y `tests/test_agendamiento.py` bajo criterios de control de acceso, validación de entradas, manejo de fechas, reglas `E, F, B, S` y coherencia con el ADR-001. Entrega una tabla con archivo y línea, severidad y separa problemas reales de sospechas.» (Ver Entrada 6 en `bitacora_ia.md`).

| Hallazgo de la IA | ¿Real o falso positivo? | Cómo lo verifiqué |
|---|---|---|
| Ausencia de verificación de rol/permisos en `agendar_cita` (`H-01`). | **Real** | Contrasté la función contra `N-07` y `HU-09` de la Semana 3: cualquier llamada directa podía registrar citas sin validar el rol del actor. |
| Posible `TypeError` en tiempo de ejecución si `fecha_hora_inicio` llega con `tzinfo` (aware) y se compara contra citas sin zona horaria (naive) (`H-02`). | **Real** | Probé en Python comparar un `datetime(..., tzinfo=timezone.utc)` con un `datetime` naive y confirmé que lanza `TypeError` no controlado. |
| Sospecha de inyección SQL dentro de `agendar_cita`. | **Falso positivo** | Revisé línea por línea `app/citas/agendamiento.py`: no existe ninguna cadena SQL ni conexión a base de datos en esta función pura. |
| Sugerencia de reemplazar `list[dict]` por un ORM como SQLAlchemy en este módulo. | **Falso positivo (sobreingeniería)** | Verifiqué contra el `ADR-001` y el contrato de la Semana 5: introducir un ORM rompe el contrato pactado y agrega complejidad innecesaria al núcleo puro. |

**Lo que la IA no encontró:** La IA no advirtió que en Python `isinstance(True, int)` evalúa a `True`, por lo que pasar `cliente_id=True` superaba la validación `cliente_id <= 0` (ya que `True == 1`). Lo detecté al revisar los casos borde de tipos en Python y agregué la comprobación explícita `isinstance(..., bool)` junto con su prueba de abuso en `tests/test_seguridad_agendamiento.py`.

## 4. Pendientes

| Pendiente | Por qué no se corrigió todavía | Plan |
|---|---|---|
| Implementar capa de persistencia en PostgreSQL y autenticación con hash `bcrypt`/`Argon2` (`RNF-03`). | El alcance del incremento actual (Semanas 5 y 6) cubre únicamente la lógica de negocio pura de `HU-01` antes de exponer los endpoints HTTP. | Desarrollar el repositorio SQL parametrizado y el middleware JWT en el siguiente incremento según el `ADR-001`. |

**Claves expuestas:** Ninguna.
