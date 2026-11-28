"""Módulo que define la clase CircuitoElectrico con sus validaciones."""


class CircuitoElectrico:
    """Modela un circuito monofásico simplificado de baja tensión."""

    def __init__(
        self,
        tension_v: float,
        potencia_w: float,
        longitud_m: float,
        limite_caida_pct: float = 3.0,
    ) -> None:
        self.validar_parametros(tension_v, potencia_w, longitud_m, limite_caida_pct)
        self.tension_v = float(tension_v)
        self.potencia_w = float(potencia_w)
        self.longitud_m = float(longitud_m)
        self.limite_caida_pct = float(limite_caida_pct)

    @staticmethod
    def validar_parametros(
        tension_v: float,
        potencia_w: float,
        longitud_m: float,
        limite_caida_pct: float,
    ) -> None:
        """Valida que los parámetros físicos del circuito sean coherentes."""
        if tension_v <= 0:
            raise ValueError("La tensión de alimentación debe ser mayor que 0 V.")
        if potencia_w <= 0:
            raise ValueError("La potencia de la carga debe ser mayor que 0 W.")
        if longitud_m <= 0:
            raise ValueError("La longitud del conductor debe ser mayor que 0 m.")
        if limite_caida_pct <= 0 or limite_caida_pct > 100:
            raise ValueError(
                "El límite de caída de tensión debe estar entre 0% (exclusivo) y 100%."
            )

    def calcular_corriente(self) -> float:
        """Calcula la corriente de operación bajo hipótesis puramente resistiva (I = P / V)."""
        return self.potencia_w / self.tension_v

    def longitud_total_bucle(self) -> float:
        """Retorna la longitud total de ida y vuelta (2 * L)."""
        return 2.0 * self.longitud_m
