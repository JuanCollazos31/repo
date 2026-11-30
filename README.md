# App de Agendamiento de Citas — Barbería Estilo & Navaja

Sistema web de agendamiento de citas para una barbería pequeña con 3 barberos en Neiva, diseñado para eliminar los cruces de horarios ocasionados por reservas manuales en WhatsApp y cuaderno físico.

---

## 1. Qué es

Aplicación modular en Python que implementa el núcleo de reservas de citas (`HU-01`) bajo una arquitectura de monolito modular (`ADR-001`). Permite validar disponibilidad por barbero, verificar el horario comercial de atención (lunes a sábado de 09:00 a 19:00), impedir el 100 % de solapamientos entre citas activas y controlar los roles autorizados para agendar.

## 2. Requisitos

* **Python:** `3.10` o superior.
* **Dependencias de ejecución:** Ninguna externa (usa únicamente la librería estándar `datetime`).
* **Dependencias de desarrollo y calidad (opcionales, en `requirements.txt`):**
  * `ruff==0.7.4` (linter de estilo, errores y seguridad).
  * `pip-audit==2.7.3` (auditoría de vulnerabilidades en dependencias).

## 3. Instalación

Clona o descomprime el repositorio en una carpeta limpia y prepara el entorno virtual:

```bash
python -m venv .venv
# En Linux / macOS:
source .venv/bin/activate
# En Windows (PowerShell):
# .venv\Scripts\Activate.ps1

pip install -r requirements.txt
cp .env.example .env
```

## 4. Ejecución

Puedes invocar la función principal `agendar_cita` desde Python o verificar el flujo de reserva directamente desde la raíz del proyecto:

```bash
python -c "from datetime import datetime; from app.citas.agendamiento import agendar_cita; print(agendar_cita(5, 2, 1, datetime(2026, 11, 28, 15, 0), 30, []))"
```

### Contrato de `agendar_cita` (`HU-01`)
* **Firma:** `agendar_cita(cliente_id: int, barbero_id: int, servicio_id: int, fecha_hora_inicio: datetime, duracion_min: int, citas_existentes: list[dict], rol_actor: str = "cliente") -> dict`
* **Entradas:** identificadores positivos (`int`), fecha y hora local (`datetime` naive), duración en minutos (`> 0`), lista de citas existentes y rol del actor (`"cliente"` o `"admin"`).
* **Salida:** diccionario con `cliente_id`, `barbero_id`, `servicio_id`, `fecha_hora_inicio`, `fecha_hora_fin` y `estado="activa"`.
* **Errores:** `PermissionError` si el rol no está autorizado; `TypeError` si algún tipo es inválido; `ValueError` si hay valores `<= 0`, domingo, fuera de `09:00–19:00` o cruce con una cita activa del mismo barbero.

## 5. Pruebas

Ejecuta toda la suite de pruebas (funcionales, casos límite y pruebas de seguridad/abuso) con un solo comando:

```bash
python -m unittest discover -s tests -v
```

Para ejecutar el linter con reglas de estilo y seguridad:

```bash
ruff check .
```

## 6. Estado del proyecto

Entrega final del seminario. Implementado: núcleo de dominio de `HU-01` (agendar cita sin cruces, horario lunes a sábado 09:00-19:00, control de rol). Diseñado pero pendiente: persistencia en PostgreSQL, API, interfaz web, auditoría (`HU-09`), Dockerfile y pipeline de integración continua. Detalle en [`docs/informe_final.md`](docs/informe_final.md) (sección 5).

Última ejecución de pruebas (2026-11-30): `python -m unittest discover -s tests -v` → 9 pruebas, OK.

## 7. Estructura

```text
Collazos_JuanEsteban_S6_Proyecto/
├── app/
│   ├── __init__.py
│   └── citas/
│       ├── __init__.py
│       └── agendamiento.py          # Lógica principal, validaciones y docstrings (HU-01)
├── tests/
│   ├── __init__.py
│   ├── test_agendamiento.py         # Pruebas funcionales y de borde (Semana 5)
│   └── test_seguridad_agendamiento.py # Pruebas de abuso de roles y tipos (Semana 6)
├── .env.example                     # Plantilla de variables de entorno sin secretos
├── .gitignore                       # Exclusión de .env, cachés y entornos virtuales
├── pyproject.toml                   # Configuración de Ruff (reglas E, F, B, S)
├── requirements.txt                 # Dependencias con versión fijada
├── docs/                            # Informe final, diapositivas, propuesta, banco de prompts y diseño (ADR-001)
├── revision_seguridad.md            # Informe de revisión de código y seguridad (Semana 6)
├── bitacora_ia.md                   # Bitácora de decisiones y prompts con IA (Semanas 5 y 6)
└── README.md                        # Documentación general del proyecto
```

## 8. Uso de IA

Durante las Semanas 5 y 6 se utilizó un asistente de código con IA para generar borradores de implementación, refactorizar validaciones, ejecutar una segunda revisión de seguridad y redactar docstrings. Todas las sugerencias fueron verificadas contra el contrato de `HU-01`, el `ADR-001` y la suite de 9 pruebas automatizadas; se descartaron propuestas de sobreingeniería (como SQLite acoplado o un ORM) y se corrigieron hallazgos reales de control de acceso y validación de tipos (`bool` vs `int` y `tzinfo`). El detalle completo de cada intervención está registrado en `bitacora_ia.md` y `revision_seguridad.md`.

## 9. Autor y licencia

* **Autor:** Juan Esteban Collazos — Ingeniería de Software, Fundación Escuela Tecnológica de Neiva (FET).
* **Curso:** Seminario Inteligencia Artificial Aplicada al Ciclo de Vida del Software (2026).
* **Licencia:** Uso académico / MIT.
