"""Pruebas automatizadas para agendar_cita (HU-01)."""

from datetime import datetime
import unittest
from app.citas.agendamiento import agendar_cita


class TestAgendarCita(unittest.TestCase):
    """Suite de pruebas unitarias para el agendamiento de citas sin cruces."""

    def test_agendar_cita_exitosa_sin_citas_previas(self):
        """Caso normal 1: reserva válida en horario disponible."""
        inicio = datetime(2026, 11, 28, 15, 0)  # Sábado 15:00
        resultado = agendar_cita(
            cliente_id=5,
            barbero_id=2,
            servicio_id=1,
            fecha_hora_inicio=inicio,
            duracion_min=30,
            citas_existentes=[],
        )
        self.assertEqual(
            resultado,
            {
                "cliente_id": 5,
                "barbero_id": 2,
                "servicio_id": 1,
                "fecha_hora_inicio": datetime(2026, 11, 28, 15, 0),
                "fecha_hora_fin": datetime(2026, 11, 28, 15, 30),
                "estado": "activa",
            },
        )

    def test_agendar_cita_exitosa_con_otro_barbero_misma_hora(self):
        """Caso normal 2: otro barbero en el mismo bloque no genera cruce."""
        citas = [
            {
                "barbero_id": 1,
                "fecha_hora_inicio": datetime(2026, 11, 28, 15, 0),
                "fecha_hora_fin": datetime(2026, 11, 28, 15, 30),
                "estado": "activa",
            }
        ]
        resultado = agendar_cita(
            cliente_id=8,
            barbero_id=2,
            servicio_id=2,
            fecha_hora_inicio=datetime(2026, 11, 28, 15, 0),
            duracion_min=45,
            citas_existentes=citas,
        )
        self.assertEqual(resultado["barbero_id"], 2)
        self.assertEqual(resultado["fecha_hora_fin"], datetime(2026, 11, 28, 15, 45))
        self.assertEqual(resultado["estado"], "activa")

    def test_agendar_cita_limite_contigua_y_cierre_jornada(self):
        """Caso límite 1: cita inicia justo al terminar otra y finaliza exactamente a las 19:00."""
        citas = [
            {
                "barbero_id": 2,
                "fecha_hora_inicio": datetime(2026, 11, 28, 18, 0),
                "fecha_hora_fin": datetime(2026, 11, 28, 18, 30),
                "estado": "activa",
            }
        ]
        resultado = agendar_cita(
            cliente_id=9,
            barbero_id=2,
            servicio_id=1,
            fecha_hora_inicio=datetime(2026, 11, 28, 18, 30),
            duracion_min=30,
            citas_existentes=citas,
        )
        self.assertEqual(resultado["fecha_hora_inicio"], datetime(2026, 11, 28, 18, 30))
        self.assertEqual(resultado["fecha_hora_fin"], datetime(2026, 11, 28, 19, 0))

    def test_agendar_cita_limite_ignora_cita_cancelada_en_mismo_horario(self):
        """Caso límite 2: una cita previamente cancelada libera el espacio."""
        citas = [
            {
                "barbero_id": 2,
                "fecha_hora_inicio": datetime(2026, 11, 28, 16, 0),
                "fecha_hora_fin": datetime(2026, 11, 28, 16, 30),
                "estado": "cancelada",
            }
        ]
        resultado = agendar_cita(
            cliente_id=12,
            barbero_id=2,
            servicio_id=1,
            fecha_hora_inicio=datetime(2026, 11, 28, 16, 0),
            duracion_min=30,
            citas_existentes=citas,
        )
        self.assertEqual(resultado["estado"], "activa")
        self.assertEqual(resultado["fecha_hora_inicio"], datetime(2026, 11, 28, 16, 0))

    def test_agendar_cita_error_solapamiento_parcial_mismo_barbero(self):
        """Caso de error (Escenario 2 HU-01): rechaza solapamiento parcial con el mismo barbero."""
        citas = [
            {
                "barbero_id": 2,
                "fecha_hora_inicio": datetime(2026, 11, 28, 15, 0),
                "fecha_hora_fin": datetime(2026, 11, 28, 15, 30),
                "estado": "activa",
            }
        ]
        with self.assertRaisesRegex(ValueError, "no está disponible"):
            agendar_cita(
                cliente_id=15,
                barbero_id=2,
                servicio_id=1,
                fecha_hora_inicio=datetime(2026, 11, 28, 15, 15),
                duracion_min=30,
                citas_existentes=citas,
            )

    def test_agendar_cita_error_fuera_de_horario_o_domingo(self):
        """Caso de error adicional: rechaza reservas en domingo o fuera de 09:00-19:00."""
        # 29 de noviembre de 2026 es domingo
        with self.assertRaises(ValueError):
            agendar_cita(
                cliente_id=5,
                barbero_id=2,
                servicio_id=1,
                fecha_hora_inicio=datetime(2026, 11, 29, 10, 0),
                duracion_min=30,
                citas_existentes=[],
            )
        # Termina a las 19:15 (excede cierre de las 19:00)
        with self.assertRaises(ValueError):
            agendar_cita(
                cliente_id=5,
                barbero_id=2,
                servicio_id=1,
                fecha_hora_inicio=datetime(2026, 11, 28, 18, 45),
                duracion_min=30,
                citas_existentes=[],
            )


if __name__ == "__main__":
    unittest.main()
