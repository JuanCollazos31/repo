"""Módulo de agendamiento de citas para la barbería (HU-01)."""

from datetime import datetime, timedelta


def agendar_cita(
    cliente_id: int,
    barbero_id: int,
    servicio_id: int,
    fecha_hora_inicio: datetime,
    duracion_min: int,
    citas_existentes: list[dict],
) -> dict:
    """Agenda una cita validando horario laboral y cruces del barbero."""
    if cliente_id <= 0 or barbero_id <= 0 or servicio_id <= 0:
        raise ValueError("Los identificadores deben ser enteros positivos")
    if duracion_min <= 0:
        raise ValueError("La duración del servicio debe ser mayor a cero")

    fecha_hora_fin = fecha_hora_inicio + timedelta(minutes=duracion_min)

    if fecha_hora_inicio.weekday() == 6:
        raise ValueError("La barbería no atiende los domingos")
    if fecha_hora_inicio.date() != fecha_hora_fin.date():
        raise ValueError("La cita no puede cruzar de día")
    if fecha_hora_inicio.hour < 9 or (
        fecha_hora_fin.hour > 19 or (fecha_hora_fin.hour == 19 and fecha_hora_fin.minute > 0)
    ):
        raise ValueError("La cita está fuera del horario de atención (09:00 a 19:00)")

    for c in citas_existentes:
        if c.get("barbero_id") == barbero_id and c.get("estado") == "activa":
            if fecha_hora_inicio < c["fecha_hora_fin"] and fecha_hora_fin > c["fecha_hora_inicio"]:
                raise ValueError("El barbero no está disponible en ese horario")

    return {
        "cliente_id": cliente_id,
        "barbero_id": barbero_id,
        "servicio_id": servicio_id,
        "fecha_hora_inicio": fecha_hora_inicio,
        "fecha_hora_fin": fecha_hora_fin,
        "estado": "activa",
    }
