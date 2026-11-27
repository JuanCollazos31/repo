"""Módulo de agendamiento de citas para la barbería (HU-01)."""

from datetime import datetime, time, timedelta

HORA_APERTURA = time(9, 0)
HORA_CIERRE = time(19, 0)
DIA_DOMINGO = 6
ESTADO_ACTIVA = "activa"


def _validar_horario_laboral(inicio: datetime, fin: datetime) -> None:
    """Verifica que el rango [inicio, fin] esté dentro de lunes a sábado de 09:00 a 19:00."""
    if inicio.weekday() == DIA_DOMINGO:
        raise ValueError("La barbería no atiende los domingos")
    if inicio.date() != fin.date():
        raise ValueError("La cita no puede cruzar de día")
    if inicio.time() < HORA_APERTURA or fin.time() > HORA_CIERRE:
        raise ValueError("La cita está fuera del horario de atención (09:00 a 19:00)")


def _existe_solapamiento(
    barbero_id: int,
    inicio: datetime,
    fin: datetime,
    citas_existentes: list[dict],
) -> bool:
    """Retorna True si existe una cita activa del mismo barbero que se cruce con [inicio, fin]."""
    for cita in citas_existentes:
        if cita.get("barbero_id") != barbero_id or cita.get("estado") != ESTADO_ACTIVA:
            continue
        if inicio < cita["fecha_hora_fin"] and fin > cita["fecha_hora_inicio"]:
            return True
    return False


def agendar_cita(
    cliente_id: int,
    barbero_id: int,
    servicio_id: int,
    fecha_hora_inicio: datetime,
    duracion_min: int,
    citas_existentes: list[dict],
) -> dict:
    """Agenda una cita validando parámetros, horario comercial y cruces del barbero."""
    if cliente_id <= 0 or barbero_id <= 0 or servicio_id <= 0:
        raise ValueError("Los identificadores deben ser enteros positivos")
    if duracion_min <= 0:
        raise ValueError("La duración del servicio debe ser mayor a cero")

    fecha_hora_fin = fecha_hora_inicio + timedelta(minutes=duracion_min)
    _validar_horario_laboral(fecha_hora_inicio, fecha_hora_fin)

    if _existe_solapamiento(barbero_id, fecha_hora_inicio, fecha_hora_fin, citas_existentes):
        raise ValueError("El barbero no está disponible en ese horario")

    return {
        "cliente_id": cliente_id,
        "barbero_id": barbero_id,
        "servicio_id": servicio_id,
        "fecha_hora_inicio": fecha_hora_inicio,
        "fecha_hora_fin": fecha_hora_fin,
        "estado": ESTADO_ACTIVA,
    }
