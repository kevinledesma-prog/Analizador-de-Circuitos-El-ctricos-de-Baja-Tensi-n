"""Módulo que define la clase Conductor eléctrico."""

from typing import Optional


class Conductor:
    """Representa un conductor eléctrico de cobre según tablas NTC 2050."""

    def __init__(
        self,
        awg: str,
        seccion_mm2: float,
        ampacidad_75c: Optional[int],
        resistencia_ohm_km: float,
        material: str = "Cobre",
        temperatura_c: int = 75,
    ) -> None:
        if seccion_mm2 <= 0:
            raise ValueError("La sección transversal debe ser mayor que cero.")
        if resistencia_ohm_km <= 0:
            raise ValueError("La resistencia por kilómetro debe ser mayor que cero.")

        self.awg = awg
        self.seccion_mm2 = seccion_mm2
        self.ampacidad_75c = ampacidad_75c
        self.resistencia_ohm_km = resistencia_ohm_km
        self.material = material
        self.temperatura_c = temperatura_c

    def resistencia_recorrido(self, longitud_m: float) -> float:
        """Calcula la resistencia total del bucle bifilar (ida y retorno: 2 * L)."""
        if longitud_m <= 0:
            raise ValueError("La longitud del recorrido debe ser mayor que cero.")
        longitud_total_km = (2.0 * longitud_m) / 1000.0
        return self.resistencia_ohm_km * longitud_total_km

    def soporta_corriente(self, corriente_a: float) -> Optional[bool]:
        """Verifica si la corriente no supera la ampacidad a 75 °C.

        Retorna None si el calibre no tiene ampacidad especificada a 75 °C (18 y 16 AWG).
        """
        if self.ampacidad_75c is None:
            return None
        return corriente_a <= self.ampacidad_75c

    def etiqueta_ampacidad(self) -> str:
        """Devuelve la ampacidad formateada para mostrar en la interfaz."""
        if self.ampacidad_75c is None:
            return "—"
        return f"{self.ampacidad_75c} A"

    def descripcion_corta(self) -> str:
        """Resumen legible del conductor para listas desplegables."""
        return (
            f"{self.awg} AWG ({self.seccion_mm2:.2f} mm² · "
            f"{self.etiqueta_ampacidad()} · {self.resistencia_ohm_km} Ω/km)"
        )
