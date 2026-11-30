"""Interfaz gráfica simplificada (Tkinter) para el Analizador de Circuitos BT."""

import tkinter as tk
from tkinter import messagebox, ttk

from data.catalogo import CatalogoConductores
from logic.analizador import AnalizadorCircuito
from models.circuito import CircuitoElectrico


class AplicacionAnalizador:
    """Ventana principal de la aplicación usando Tkinter básico."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Analizador de Circuitos Eléctricos BT")
        self.root.geometry("880x660")

        # Instanciamos el catálogo y el analizador (POO)
        self.catalogo = CatalogoConductores()
        self.analizador = AnalizadorCircuito()
        self.conductores = self.catalogo.obtener_todos()

        self._crear_interfaz()
        self.calcular()

    def _crear_interfaz(self) -> None:
        # 1. Hipótesis del modelo simplificado
        marco_hip = tk.LabelFrame(self.root, text="Hipótesis del Modelo Simplificado", padx=10, pady=5)
        marco_hip.pack(fill=tk.X, padx=10, pady=5)
        texto_hip = " | ".join(self.analizador.HIPOTESIS_MODELO)
        tk.Label(marco_hip, text=texto_hip, wraplength=830, justify=tk.LEFT).pack(anchor="w")

        # 2. Datos de entrada del circuito
        marco_datos = tk.LabelFrame(self.root, text="1. Datos del Circuito", padx=10, pady=8)
        marco_datos.pack(fill=tk.X, padx=10, pady=5)

        self.entrada_tension = self._crear_campo(marco_datos, "Tensión (V):", "220", 0)
        self.entrada_potencia = self._crear_campo(marco_datos, "Potencia:", "4400", 1)
        self.combo_unidad_p = ttk.Combobox(marco_datos, values=["W", "kW"], state="readonly", width=5)
        self.combo_unidad_p.current(0)
        self.combo_unidad_p.grid(row=1, column=2, padx=4, pady=2, sticky="w")
        self.entrada_longitud = self._crear_campo(marco_datos, "Longitud (m):", "40", 2)
        self.entrada_limite = self._crear_campo(marco_datos, "Límite Caída (%):", "3.0", 3)

        self.lbl_corriente = tk.Label(marco_datos, text="Corriente (I): 20.00 A", font=("Arial", 10, "bold"))
        self.lbl_corriente.grid(row=4, column=0, columnspan=2, sticky="w", pady=(6, 0))

        # 3. Selección de 3 conductores
        marco_cond = tk.LabelFrame(self.root, text="2. Selección de 3 Conductores (hasta 1/0)", padx=10, pady=8)
        marco_cond.pack(fill=tk.X, padx=10, pady=5)

        opciones = [c.descripcion_corta() for c in self.conductores]
        self.combos = []
        defectos = [3, 4, 5]  # 12 AWG, 10 AWG, 8 AWG

        for i in range(3):
            tk.Label(marco_cond, text=f"Alternativa {i + 1}:").grid(row=i, column=0, sticky="w", pady=3)
            combo = ttk.Combobox(marco_cond, values=opciones, state="readonly", width=48)
            combo.current(defectos[i])
            combo.grid(row=i, column=1, padx=8, pady=3)
            self.combos.append(combo)

        # Botones de acción
        frame_botones = tk.Frame(self.root)
        frame_botones.pack(pady=6)
        tk.Button(frame_botones, text="Calcular y Comparar", command=self.calcular, bg="#2563eb", fg="white", padx=12, pady=4).pack(side=tk.LEFT, padx=5)
        tk.Button(frame_botones, text="Ver Tabla NTC 2050", command=self.mostrar_tabla, padx=12, pady=4).pack(side=tk.LEFT, padx=5)

        # 4. Esquema simplificado del circuito
        marco_esq = tk.LabelFrame(self.root, text="3. Esquema Simplificado del Circuito", padx=10, pady=5)
        marco_esq.pack(fill=tk.X, padx=10, pady=5)
        self.canvas = tk.Canvas(marco_esq, width=780, height=90, bg="white")
        self.canvas.pack()

        # 5. Tabla comparativa de resultados
        marco_res = tk.LabelFrame(self.root, text="4. Resultados Comparativos", padx=10, pady=5)
        marco_res.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        columnas = ("op", "awg", "corr", "amp", "res", "dv", "pct", "loss", "estado")
        self.tabla = ttk.Treeview(marco_res, columns=columnas, show="headings", height=4)
        titulos = {
            "op": "Opción", "awg": "Calibre", "corr": "Corriente (A)",
            "amp": "Ampacidad 75°C", "res": "R Bucle (Ω)", "dv": "Caída (V)",
            "pct": "Caída (%)", "loss": "Pérdidas (W)", "estado": "Dictamen"
        }
        for col in columnas:
            self.tabla.heading(col, text=titulos[col])
            self.tabla.column(col, width=90, anchor=tk.CENTER)
        self.tabla.pack(fill=tk.BOTH, expand=True)

    def _crear_campo(self, padre: tk.Widget, texto: str, valor: str, fila: int) -> tk.Entry:
        tk.Label(padre, text=texto).grid(row=fila, column=0, sticky="w", pady=2)
        entrada = tk.Entry(padre, width=20)
        entrada.insert(0, valor)
        entrada.grid(row=fila, column=1, padx=8, pady=2, sticky="w")
        return entrada

    def _dibujar_esquema(self, v: float, p: float, i_val: float, l_val: float) -> None:
        self.canvas.delete("all")
        # Fuente (círculo), cables (líneas), resistencia (rectángulo) y carga (rectángulo)
        self.canvas.create_oval(40, 20, 90, 70, fill="#f1f5f9", width=2)
        self.canvas.create_text(65, 45, text=f"{v:g} V")
        self.canvas.create_line(90, 30, 280, 30, width=2)
        self.canvas.create_rectangle(280, 20, 380, 40, fill="#dbeafe", width=2)
        self.canvas.create_text(330, 30, text=f"R (2×{l_val:g}m)")
        self.canvas.create_line(380, 30, 620, 30, width=2)
        self.canvas.create_text(185, 18, text=f"I = {i_val:.2f} A →", fill="blue")
        self.canvas.create_rectangle(620, 20, 710, 75, fill="#eff6ff", width=2)
        self.canvas.create_text(665, 47, text=f"CARGA\n{p:g} W")
        self.canvas.create_line(620, 65, 90, 65, width=2)

    def calcular(self) -> None:
        """Valida los datos, ejecuta el análisis y actualiza la pantalla."""
        try:
            v = float(self.entrada_tension.get())
            p_valor = float(self.entrada_potencia.get())
            p = p_valor * 1000.0 if self.combo_unidad_p.get() == "kW" else p_valor
            l_m = float(self.entrada_longitud.get())
            lim = float(self.entrada_limite.get())

            circuito = CircuitoElectrico(v, p, l_m, lim)
            seleccionados = [self.conductores[c.current()] for c in self.combos]
            resultados = self.analizador.comparar_alternativas(circuito, seleccionados)
        except ValueError as error:
            messagebox.showerror("Error en los datos", str(error))
            return

        corriente = circuito.calcular_corriente()
        self.lbl_corriente.config(text=f"Corriente de operación (I): {corriente:.2f} A")
        self._dibujar_esquema(v, p, corriente, l_m)

        # Limpiar y llenar la tabla de resultados
        for fila in self.tabla.get_children():
            self.tabla.delete(fila)

        for r in resultados:
            if r.cumple_caida and r.cumple_ampacidad is not False:
                estado = "Cumple"
            else:
                estado = "Excede"
            self.tabla.insert("", tk.END, values=(
                r.etiqueta_opcion,
                f"{r.conductor.awg} AWG",
                f"{r.corriente_a:.2f} A",
                r.conductor.etiqueta_ampacidad(),
                f"{r.resistencia_bucle_ohm:.4f}",
                f"{r.caida_tension_v:.2f} V",
                f"{r.caida_tension_pct:.2f}%",
                f"{r.perdidas_resistivas_w:.1f} W",
                estado,
            ))

    def mostrar_tabla(self) -> None:
        """Muestra en una ventana simple los datos del catálogo NTC 2050."""
        ventana = tk.Toplevel(self.root)
        ventana.title("Tabla de Conductores NTC 2050 (hasta 1/0)")
        texto = "Calibre | Sección (mm²) | Ampacidad 75°C | Resistencia (Ω/km)\n"
        texto += "-" * 62 + "\n"
        for c in self.conductores:
            texto += f"{c.awg:>5} AWG | {c.seccion_mm2:>10.2f} | {c.etiqueta_ampacidad():>14} | {c.resistencia_ohm_km:>10}\n"
        tk.Label(ventana, text=texto, font=("Consolas", 10), justify=tk.LEFT, padx=15, pady=15).pack()
