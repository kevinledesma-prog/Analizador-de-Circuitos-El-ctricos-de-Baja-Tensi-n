"""Catálogo de conductores basado en NTC 2050 (Tabla 310.15(B)(16) y Tabla 8)."""

from typing import List
from models.conductor import Conductor


class CatalogoConductores:
    """Administra la tabla de propiedades eléctricas de conductores de cobre hasta 1/0 AWG."""

    def __init__(self) -> None:
        self._conductores: List[Conductor] = [
            Conductor(awg="18", seccion_mm2=0.82, ampacidad_75c=None, resistencia_ohm_km=26.1),
            Conductor(awg="16", seccion_mm2=1.31, ampacidad_75c=None, resistencia_ohm_km=16.4),
            Conductor(awg="14", seccion_mm2=2.08, ampacidad_75c=20, resistencia_ohm_km=10.3),
            Conductor(awg="12", seccion_mm2=3.30, ampacidad_75c=25, resistencia_ohm_km=6.50),
            Conductor(awg="10", seccion_mm2=5.25, ampacidad_75c=35, resistencia_ohm_km=4.07),
            Conductor(awg="8", seccion_mm2=8.36, ampacidad_75c=50, resistencia_ohm_km=2.55),
            Conductor(awg="6", seccion_mm2=13.29, ampacidad_75c=65, resistencia_ohm_km=1.608),
            Conductor(awg="4", seccion_mm2=21.14, ampacidad_75c=85, resistencia_ohm_km=1.010),
            Conductor(awg="3", seccion_mm2=26.66, ampacidad_75c=100, resistencia_ohm_km=0.802),
            Conductor(awg="2", seccion_mm2=33.62, ampacidad_75c=115, resistencia_ohm_km=0.634),
            Conductor(awg="1", seccion_mm2=42.20, ampacidad_75c=130, resistencia_ohm_km=0.505),
            Conductor(awg="1/0", seccion_mm2=53.50, ampacidad_75c=150, resistencia_ohm_km=0.399),
        ]

    def obtener_todos(self) -> List[Conductor]:
        """Retorna la lista completa de conductores disponibles en el catálogo."""
        return list(self._conductores)

    def buscar_por_awg(self, awg: str) -> Conductor:
        """Busca un conductor por su calibre AWG (ej. '12', '1/0')."""
        calibre_limpio = str(awg).strip()
        for conductor in self._conductores:
            if conductor.awg == calibre_limpio:
                return conductor
        raise ValueError(f"El calibre '{awg}' no existe en el catálogo (disponible hasta 1/0).")
