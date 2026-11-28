"""Lógica principal para el análisis de caída de tensión y pérdidas resistivas."""

from dataclasses import dataclass
from typing import List, Optional

from models.circuito import CircuitoElectrico
from models.conductor import Conductor


@dataclass
class ResultadoEvaluacion:
    """Almacena los resultados calculados para una alternativa de conductor."""

    etiqueta_opcion: str
    conductor: Conductor
    corriente_a: float
    resistencia_bucle_ohm: float
    caida_tension_v: float
    caida_tension_pct: float
    perdidas_resistivas_w: float
    tension_en_carga_v: float
    cumple_caida: bool
    cumple_ampacidad: Optional[bool]


class AnalizadorCircuito:
    """Ejecuta el modelo eléctrico simplificado sobre circuitos y conductores."""

    HIPOTESIS_MODELO = (
        "1. Circuito monofásico bifilar (ida y retorno: 2·L)",
        "2. Carga puramente resistiva (cos φ = 1.0)",
        "3. Cobre a 75 °C (Tipos THW/THWN · Tabla 310.15(B)(16))",
        "4. Resistencia CC a 75 °C Cobre no recubierto (Tabla 8)",
        "5. Reactancia inductiva despreciable (XL ≈ 0)",
    )

    def evaluar_conductor(
        self,
        circuito: CircuitoElectrico,
        conductor: Conductor,
        etiqueta_opcion: str = "Opción",
    ) -> ResultadoEvaluacion:
        """Calcula corriente, resistencia del recorrido, caída de tensión y pérdidas."""
        corriente_a = circuito.calcular_corriente()
        resistencia_bucle = conductor.resistencia_recorrido(circuito.longitud_m)

        # Ley de Ohm: ΔV = I * R_bucle
        caida_v = corriente_a * resistencia_bucle
        caida_pct = (caida_v / circuito.tension_v) * 100.0

        # Pérdidas por efecto Joule: P_loss = I^2 * R_bucle
        perdidas_w = (corriente_a ** 2) * resistencia_bucle

        # Tensión útil que llega a la carga (protegida contra valores negativos extremos)
        tension_carga = max(0.0, circuito.tension_v - caida_v)

        cumple_caida = caida_pct <= circuito.limite_caida_pct
        cumple_ampacidad = conductor.soporta_corriente(corriente_a)

        return ResultadoEvaluacion(
            etiqueta_opcion=etiqueta_opcion,
            conductor=conductor,
            corriente_a=corriente_a,
            resistencia_bucle_ohm=resistencia_bucle,
            caida_tension_v=caida_v,
            caida_tension_pct=caida_pct,
            perdidas_resistivas_w=perdidas_w,
            tension_en_carga_v=tension_carga,
            cumple_caida=cumple_caida,
            cumple_ampacidad=cumple_ampacidad,
        )

    def comparar_alternativas(
        self,
        circuito: CircuitoElectrico,
        conductores: List[Conductor],
    ) -> List[ResultadoEvaluacion]:
        """Compara al menos tres alternativas de conductor frente al límite configurado."""
        if len(conductores) < 3:
            raise ValueError(
                "Se deben seleccionar al menos 3 conductores para realizar la comparación."
            )

        etiquetas = ["Opción A", "Opción B", "Opción C"]
        resultados: List[ResultadoEvaluacion] = []

        for indice, conductor in enumerate(conductores):
            etiqueta = (
                etiquetas[indice] if indice < len(etiquetas) else f"Opción {indice + 1}"
            )
            resultado = self.evaluar_conductor(circuito, conductor, etiqueta)
            resultados.append(resultado)

        return resultados
