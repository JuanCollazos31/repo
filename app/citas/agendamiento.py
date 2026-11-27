"""Módulo de agendamiento de citas para la barbería (HU-01)."""

from datetime import datetime


def agendar_cita(
    cliente_id: int,
    barbero_id: int,
    servicio_id: int,
    fecha_hora_inicio: datetime,
    duracion_min: int,
    citas_existentes: list[dict],
) -> dict:
    """Agenda una cita validando horario laboral y cruces del barbero."""
    raise NotImplementedError("Pendiente de implementación (pruebas en rojo)")
