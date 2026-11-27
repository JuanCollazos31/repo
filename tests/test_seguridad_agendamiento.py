"""Pruebas de seguridad y abuso para agendar_cita (Semana 6)."""

from datetime import datetime, timezone
import unittest
from app.citas.agendamiento import agendar_cita


class TestSeguridadAgendamiento(unittest.TestCase):
    """Pruebas de control de acceso, validación estricta de tipos y zonas horarias."""

    def test_abuso_rol_barbero_o_invitado_no_puede_agendar_cita(self):
        """Prueba de abuso: un rol no autorizado ('barbero' o 'invitado') recibe PermissionError."""
        inicio = datetime(2026, 11, 28, 10, 0)
        with self.assertRaises(PermissionError):
            agendar_cita(
                cliente_id=5,
                barbero_id=2,
                servicio_id=1,
                fecha_hora_inicio=inicio,
                duracion_min=30,
                citas_existentes=[],
                rol_actor="barbero",
            )
        with self.assertRaises(PermissionError):
            agendar_cita(
                cliente_id=5,
                barbero_id=2,
                servicio_id=1,
                fecha_hora_inicio=inicio,
                duracion_min=30,
                citas_existentes=[],
                rol_actor="invitado",
            )

    def test_abuso_parametros_tipo_invalido_o_booleano(self):
        """Prueba de seguridad: rechaza booleanos o cadenas inyectadas en identificadores."""
        inicio = datetime(2026, 11, 28, 10, 0)
        with self.assertRaises(TypeError):
            agendar_cita(
                cliente_id=True,
                barbero_id=2,
                servicio_id=1,
                fecha_hora_inicio=inicio,
                duracion_min=30,
                citas_existentes=[],
            )
        with self.assertRaises(TypeError):
            agendar_cita(
                cliente_id="5 OR 1=1",  # type: ignore[arg-type]
                barbero_id=2,
                servicio_id=1,
                fecha_hora_inicio=inicio,
                duracion_min=30,
                citas_existentes=[],
            )

    def test_abuso_datetime_con_zona_horaria_evita_error_de_comparacion(self):
        """Prueba de robustez: rechaza datetime aware para evitar TypeError al comparar con naive."""
        inicio_aware = datetime(2026, 11, 28, 10, 0, tzinfo=timezone.utc)
        with self.assertRaises(ValueError):
            agendar_cita(
                cliente_id=5,
                barbero_id=2,
                servicio_id=1,
                fecha_hora_inicio=inicio_aware,
                duracion_min=30,
                citas_existentes=[],
            )


if __name__ == "__main__":
    unittest.main()
