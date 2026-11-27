# App de Agendamiento de Citas — Barbería Estilo & Navaja

Proyecto final del **Seminario Inteligencia Artificial Aplicada al Ciclo de Vida del Software** (Ingeniería de Software, FET, Neiva).  
Autor: **Juan Esteban Collazos**

## Funcionalidad de la semana 5

### Historia de usuario seleccionada (Semana 3)
* **Identificador:** `HU-01` (Prioridad: **Must**)
* **Historia:** Como cliente, quiero agendar una cita seleccionando servicio, barbero, fecha y hora para asegurar mi turno sin tener que esperar. *(Necesidades de origen: N-01, N-03)*
* **Criterios de aceptación:**
  * **Escenario 1 (éxito):** Dado que el barbero «Carlos Ruiz» atiende el sábado 28 de noviembre de 2026 a las 15:00 y el servicio «Corte clásico» dura 30 minutos sin citas previas en ese lapso, cuando el cliente «Mateo López» confirma la reserva para las 15:00, entonces el sistema registra la cita de 15:00 a 15:30 y muestra la confirmación con fecha, hora y barbero.
  * **Escenario 2 (error):** Dado que el barbero «Carlos Ruiz» ya tiene una cita de 15:00 a 15:30 el sábado 28 de noviembre de 2026, cuando otro cliente intenta agendar con «Carlos Ruiz» a las 15:15, entonces el sistema rechaza la reserva y muestra el mensaje de que el barbero no está disponible en ese horario.

### Contrato de la función principal
* **Módulo:** `app/citas/agendamiento.py`
* **Firma:**
```python
def agendar_cita(
    cliente_id: int,
    barbero_id: int,
    servicio_id: int,
    fecha_hora_inicio: datetime,
    duracion_min: int,
    citas_existentes: list[dict],
) -> dict:
```
* **Qué recibe:**
  * `cliente_id` (`int`): identificador positivo del cliente que solicita la reserva.
  * `barbero_id` (`int`): identificador positivo del barbero seleccionado.
  * `servicio_id` (`int`): identificador positivo del servicio elegido.
  * `fecha_hora_inicio` (`datetime`): fecha y hora de inicio solicitada (hora local sin zona horaria).
  * `duracion_min` (`int`): duración del servicio en minutos (`> 0`).
  * `citas_existentes` (`list[dict]`): lista de citas registradas; cada diccionario contiene `barbero_id` (`int`), `fecha_hora_inicio` (`datetime`), `fecha_hora_fin` (`datetime`) y `estado` (`str`, p. ej. `"activa"` o `"cancelada"`).
* **Qué devuelve:**
  * `dict`: representación de la nueva cita confirmada con las claves `cliente_id`, `barbero_id`, `servicio_id`, `fecha_hora_inicio`, `fecha_hora_fin` y `estado` (`"activa"`).
* **Supuestos y casos límite:**
  * Horario comercial de atención: **lunes a sábado, de 09:00 a 19:00** (domingos cerrado, `weekday() == 6`).
  * Una cita que termina exactamente a las `19:00` es válida (caso límite superior).
  * Dos citas del mismo barbero son adyacentes y válidas si una termina exactamente cuando empieza la siguiente (`fin_existente == inicio_nueva` o `fin_nueva == inicio_existente`).
  * Las citas con `estado != "activa"` (por ejemplo `"cancelada"`) no bloquean el horario.
  * Solo se usan módulos de la librería estándar de Python (`datetime`).
* **Excepciones (`ValueError`):**
  * Si `duracion_min <= 0` o algún identificador (`cliente_id`, `barbero_id`, `servicio_id`) es `<= 0`.
  * Si la fecha cae en domingo o la cita inicia antes de las `09:00` o termina después de las `19:00` (o cruza de día).
  * Si existe solapamiento horario con una cita `"activa"` del mismo barbero (`inicio_nueva < fin_existente and fin_nueva > inicio_existente`).

### Ejemplos de entrada y salida

1. **Reserva válida en horario libre (caso normal):**
   * **Entrada:** `cliente_id=5, barbero_id=2, servicio_id=1, fecha_hora_inicio=datetime(2026, 11, 28, 15, 0), duracion_min=30, citas_existentes=[]`
   * **Salida:** `{"cliente_id": 5, "barbero_id": 2, "servicio_id": 1, "fecha_hora_inicio": datetime(2026, 11, 28, 15, 0), "fecha_hora_fin": datetime(2026, 11, 28, 15, 30), "estado": "activa"}`

2. **Reserva contigua exactamente al finalizar otra cita (caso límite):**
   * **Entrada:** Cita existente del barbero `2` de `15:00` a `15:30`; nueva solicitud para barbero `2` a las `15:30` con `duracion_min=30`.
   * **Salida:** Diccionario de cita confirmada con `fecha_hora_inicio=datetime(2026, 11, 28, 15, 30)` y `fecha_hora_fin=datetime(2026, 11, 28, 16, 0)`.

3. **Solapamiento parcial con cita activa del mismo barbero (caso de error):**
   * **Entrada:** Cita existente del barbero `2` de `15:00` a `15:30` (`estado="activa"`); nueva solicitud para barbero `2` a las `15:15` con `duracion_min=30`.
   * **Salida:** Lanza `ValueError("El barbero no está disponible en ese horario")`.

### Cómo ejecutar las pruebas
Desde la raíz del repositorio, ejecuta con `pytest` o con el ejecutor estándar `unittest`:
```bash
pytest -v
# o sin dependencias externas:
python -m unittest discover -s tests -v
```
