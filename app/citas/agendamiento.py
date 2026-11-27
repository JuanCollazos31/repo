"""Módulo de agendamiento de citas para la barbería (HU-01, HU-09).

Implementa la lógica de negocio pura para reservar citas validando:
- Control de acceso por rol autorizado (cliente o administrador).
- Integridad de tipos y valores positivos de entrada.
- Horario comercial de lunes a sábado (09:00 a 19:00).
- Prevención del 100 % de solapamientos horarios para un mismo barbero.
"""

from datetime import datetime, time, timedelta

HORA_APERTURA = time(9, 0)
HORA_CIERRE = time(19, 0)
DIA_DOMINGO = 6
ESTADO_ACTIVA = "activa"
ROLES_AUTORIZADOS_AGENDAR = frozenset({"cliente", "admin"})


def _validar_permiso_agendar(rol_actor: str) -> None:
    """Verifica que el rol del actor tenga permiso para registrar citas.

    Args:
        rol_actor: Rol autenticado que solicita la operación ("cliente", "barbero" o "admin").

    Raises:
        PermissionError: Si el rol no está autorizado para agendar citas.
    """
    if rol_actor not in ROLES_AUTORIZADOS_AGENDAR:
        raise PermissionError(f"El rol '{rol_actor}' no tiene permiso para agendar citas")


def _validar_entradas_cita(
    cliente_id: int,
    barbero_id: int,
    servicio_id: int,
    fecha_hora_inicio: datetime,
    duracion_min: int,
    citas_existentes: list[dict],
) -> None:
    """Valida tipos, rangos numéricos y consistencia temporal de los parámetros de entrada.

    Args:
        cliente_id: Identificador entero positivo del cliente.
        barbero_id: Identificador entero positivo del barbero.
        servicio_id: Identificador entero positivo del servicio.
        fecha_hora_inicio: Fecha y hora de inicio (datetime sin zona horaria ambigua).
        duracion_min: Duración del servicio en minutos (> 0).
        citas_existentes: Lista de diccionarios con citas registradas.

    Raises:
        TypeError: Si los tipos de datos no corresponden al contrato.
        ValueError: Si algún identificador o duración es <= 0, o si datetime tiene tzinfo.
    """
    if (
        isinstance(cliente_id, bool)
        or isinstance(barbero_id, bool)
        or isinstance(servicio_id, bool)
        or isinstance(duracion_min, bool)
    ):
        raise TypeError("Los identificadores y la duración deben ser enteros, no booleanos")
    if not all(isinstance(x, int) for x in (cliente_id, barbero_id, servicio_id, duracion_min)):
        raise TypeError("Los identificadores y la duración deben ser enteros")
    if not isinstance(fecha_hora_inicio, datetime):
        raise TypeError("fecha_hora_inicio debe ser una instancia de datetime")
    if fecha_hora_inicio.tzinfo is not None:
        raise ValueError("fecha_hora_inicio debe expresarse en hora local sin tzinfo")
    if not isinstance(citas_existentes, list):
        raise TypeError("citas_existentes debe ser una lista de diccionarios")
    if cliente_id <= 0 or barbero_id <= 0 or servicio_id <= 0:
        raise ValueError("Los identificadores deben ser enteros positivos")
    if duracion_min <= 0:
        raise ValueError("La duración del servicio debe ser mayor a cero")


def _validar_horario_laboral(inicio: datetime, fin: datetime) -> None:
    """Verifica que el intervalo [inicio, fin] esté dentro de lunes a sábado de 09:00 a 19:00.

    Args:
        inicio: Fecha y hora de inicio de la cita.
        fin: Fecha y hora calculada de finalización de la cita.

    Raises:
        ValueError: Si es domingo, cruza de día o sale del horario 09:00–19:00.
    """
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
    """Comprueba si existe alguna cita activa del mismo barbero que se cruce con [inicio, fin].

    Args:
        barbero_id: Identificador del barbero a consultar.
        inicio: Inicio de la cita propuesta.
        fin: Fin de la cita propuesta.
        citas_existentes: Colección de citas registradas.

    Returns:
        True si existe al menos una cita activa solapada; False en caso contrario.
    """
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
    rol_actor: str = "cliente",
) -> dict:
    """Agenda una nueva cita validando autorización, entradas, horario comercial y cruces.

    Args:
        cliente_id: Identificador positivo del cliente que recibe el servicio.
        barbero_id: Identificador positivo del barbero asignado.
        servicio_id: Identificador positivo del servicio solicitado.
        fecha_hora_inicio: Fecha y hora local de inicio de la cita.
        duracion_min: Duración del servicio en minutos (> 0).
        citas_existentes: Lista de citas actuales para verificar disponibilidad.
        rol_actor: Rol del usuario autenticado que ejecuta la reserva (por defecto "cliente").

    Returns:
        Diccionario con los datos de la cita creada y estado "activa".

    Raises:
        PermissionError: Si rol_actor no tiene permiso para agendar citas.
        TypeError: Si alguno de los parámetros no cumple el tipo esperado.
        ValueError: Si los valores son negativos/cero, fuera de horario o hay cruce de agenda.
    """
    _validar_permiso_agendar(rol_actor)
    _validar_entradas_cita(
        cliente_id=cliente_id,
        barbero_id=barbero_id,
        servicio_id=servicio_id,
        fecha_hora_inicio=fecha_hora_inicio,
        duracion_min=duracion_min,
        citas_existentes=citas_existentes,
    )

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
