"""Casos de prueba requeridos (normal, condición límite y entrada inválida)."""

import unittest

from data.catalogo import CatalogoConductores
from logic.analizador import AnalizadorCircuito
from models.circuito import CircuitoElectrico


class TestAnalizadorCircuitos(unittest.TestCase):
    """Pruebas unitarias para validar el modelo eléctrico y el manejo de errores."""

    def setUp(self) -> None:
        self.catalogo = CatalogoConductores()
        self.analizador = AnalizadorCircuito()

    def test_caso_1_funcionamiento_normal(self) -> None:
        """Caso 1 (Normal): V=220V, P=4400W, L=40m, límite=3% comparando 12, 10 y 8 AWG."""
        circuito = CircuitoElectrico(
            tension_v=220, potencia_w=4400, longitud_m=40, limite_caida_pct=3.0
        )
        conductores = [
            self.catalogo.buscar_por_awg("12"),
            self.catalogo.buscar_por_awg("10"),
            self.catalogo.buscar_por_awg("8"),
        ]

        resultados = self.analizador.comparar_alternativas(circuito, conductores)

        self.assertEqual(len(resultados), 3)
        # Corriente esperada: 4400 / 220 = 20.0 A
        self.assertAlmostEqual(resultados[0].corriente_a, 20.0, places=2)

        # 12 AWG (6.50 ohm/km): R = 0.5200 ohm, ΔV = 10.40 V (4.73%) -> No cumple
        self.assertAlmostEqual(resultados[0].resistencia_bucle_ohm, 0.5200, places=4)
        self.assertAlmostEqual(resultados[0].caida_tension_pct, 4.73, places=2)
        self.assertFalse(resultados[0].cumple_caida)

        # 10 AWG (4.07 ohm/km): R = 0.3256 ohm, ΔV = 6.51 V (2.96%) -> Cumple
        self.assertAlmostEqual(resultados[1].resistencia_bucle_ohm, 0.3256, places=4)
        self.assertAlmostEqual(resultados[1].caida_tension_pct, 2.96, places=2)
        self.assertTrue(resultados[1].cumple_caida)

        # 8 AWG (2.55 ohm/km): R = 0.2040 ohm, ΔV = 4.08 V (1.85%) -> Cumple
        self.assertAlmostEqual(resultados[2].resistencia_bucle_ohm, 0.2040, places=4)
        self.assertAlmostEqual(resultados[2].caida_tension_pct, 1.85, places=2)
        self.assertTrue(resultados[2].cumple_caida)

    def test_caso_2_condicion_limite(self) -> None:
        """Caso 2 (Límite): Caída exactamente igual al límite (3.00%) y corriente igual a ampacidad."""
        # Con 10 AWG (4.07 ohm/km), L=40m -> R_bucle = 0.3256 ohm.
        # Si P = 4460.688 W y V = 220 V -> I = 20.27585 A -> ΔV = 6.60 V -> exactamente 3.00%
        potencia_exacta = (0.03 * (220 ** 2)) / 0.3256
        circuito = CircuitoElectrico(
            tension_v=220,
            potencia_w=potencia_exacta,
            longitud_m=40,
            limite_caida_pct=3.0,
        )
        cond_10 = self.catalogo.buscar_por_awg("10")
        resultado = self.analizador.evaluar_conductor(circuito, cond_10)

        self.assertAlmostEqual(resultado.caida_tension_pct, 3.00, places=4)
        self.assertTrue(resultado.cumple_caida)

        # Además verificar ampacidad exacta en 14 AWG (límite 20 A con I = 20.0 A)
        circuito_20a = CircuitoElectrico(tension_v=220, potencia_w=4400, longitud_m=10)
        cond_14 = self.catalogo.buscar_por_awg("14")
        res_14 = self.analizador.evaluar_conductor(circuito_20a, cond_14)
        self.assertTrue(res_14.cumple_ampacidad)

    def test_caso_3_entradas_invalidas_y_excepcionales(self) -> None:
        """Caso 3 (Inválida / Excepcional): Tensión cero/negativa, menos de 3 conductores y caída extrema."""
        # Tensión <= 0 debe lanzar ValueError
        with self.assertRaises(ValueError):
            CircuitoElectrico(tension_v=0, potencia_w=1000, longitud_m=20)

        with self.assertRaises(ValueError):
            CircuitoElectrico(tension_v=-120, potencia_w=1000, longitud_m=20)

        # Menos de 3 conductores para comparar debe lanzar ValueError
        circuito_valido = CircuitoElectrico(tension_v=220, potencia_w=2200, longitud_m=20)
        with self.assertRaises(ValueError):
            self.analizador.comparar_alternativas(
                circuito_valido, [self.catalogo.buscar_por_awg("12")]
            )

        # Situación excepcional: línea extremadamente larga donde ΔV > V (tensión en carga se limita a 0 V)
        circuito_extremo = CircuitoElectrico(
            tension_v=120, potencia_w=6000, longitud_m=500, limite_caida_pct=3.0
        )
        cond_14 = self.catalogo.buscar_por_awg("14")
        res_extremo = self.analizador.evaluar_conductor(circuito_extremo, cond_14)
        self.assertEqual(res_extremo.tension_en_carga_v, 0.0)
        self.assertFalse(res_extremo.cumple_caida)


if __name__ == "__main__":
    unittest.main()
