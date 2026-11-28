# ⚡ Analizador de Circuitos Eléctricos de Baja Tensión (NTC 2050)

Proyecto formativo en **Python** con **Programación Orientada a Objetos (POO)** e interfaz gráfica en **Tkinter**, diseñado para evaluar alternativas de conductores de cobre hasta el calibre **1/0 AWG** frente a un límite configurable de caída de tensión.

> **Nota formativa:** Esta herramienta trabaja con un modelo eléctrico simplificado con fines académicos y no sustituye un diseño eléctrico reglamentario.

---

## 1. Requisitos e Instalación
Este proyecto utiliza **únicamente la librería estándar de Python 3** (`tkinter`, `dataclasses`, `unittest`), por lo que **no requiere instalar paquetes externos**.

### Cómo ejecutar la aplicación
```bash
python main.py
```

### Cómo ejecutar las pruebas automatizadas
```bash
python -m unittest discover -s tests -v
```

---

## 2. Estructura del Proyecto (Arquitectura Modular POO)

```text
circuitos-electricos/
├── main.py                 # Punto de entrada de la aplicación
├── models/                 # Modelos de dominio (POO)
│   ├── conductor.py        # Clase Conductor (propiedades físicas y cálculo de R)
│   └── circuito.py         # Clase CircuitoElectrico (validaciones e I = P/V)
├── data/                   # Capa de datos
│   └── catalogo.py         # Clase CatalogoConductores (NTC 2050 Tablas 310.15(B)(16) y 8)
├── logic/                  # Lógica de negocio
│   └── analizador.py       # Clases AnalizadorCircuito y ResultadoEvaluacion
├── gui/                    # Interfaz gráfica
│   └── app.py              # Clase AplicacionAnalizador (Tkinter + Canvas)
├── tests/                  # Pruebas unitarias
│   └── test_analizador.py  # Los 3 casos de prueba exigidos
└── README.md               # Documentación del proyecto
```

---

## 3. Hipótesis del Modelo Simplificado
1. **Circuito monofásico bifilar:** La corriente recorre la línea de ida y la de retorno ($2 \times L$).
2. **Carga puramente resistiva:** Factor de potencia unitario ($\cos \phi = 1.0$), por lo que $I = P / V$.
3. **Temperatura de referencia de 75 °C:** Ampacidad tomada de la **Tabla 310.15(B)(16)** de la NTC 2050 para conductores de cobre (tipos THW/THWN) hasta calibre **1/0 AWG**.
4. **Resistencia eléctrica a 75 °C:** Tomada de la **Tabla 8** de la NTC 2050 para cobre no recubierto ($\Omega/\text{km}$).
5. **Reactancia inductiva despreciable:** $X_L \approx 0$.

---

## 4. Casos de Prueba Documentados

Los tres casos están implementados y automatizados en `tests/test_analizador.py`:

### Caso 1: Funcionamiento Normal
* **Entradas:** $V = 220\text{ V}$, $P = 4400\text{ W}$, $L = 40\text{ m}$, límite $= 3.0\%$, comparando **12 AWG**, **10 AWG** y **8 AWG**.
* **Resultado esperado:** Corriente $I = 20.00\text{ A}$.
  * **12 AWG** ($6.50\ \Omega/\text{km}$): $R = 0.5200\ \Omega$, $\Delta V = 4.73\%$ $\rightarrow$ **Rechazado** ($> 3\%$).
  * **10 AWG** ($4.07\ \Omega/\text{km}$): $R = 0.3256\ \Omega$, $\Delta V = 2.96\%$ $\rightarrow$ **Cumple** ($\le 3\%$).
  * **8 AWG** ($2.55\ \Omega/\text{km}$): $R = 0.2040\ \Omega$, $\Delta V = 1.85\%$ $\rightarrow$ **Cumple** ($\le 3\%$).
* **Resultado observado:** Coincide exactamente con el cálculo manual y actualiza los semáforos verde/rojo en la interfaz.

### Caso 2: Condición Límite
* **Entradas:** Circuito ajustado en **10 AWG** ($L = 40\text{ m}$, $V = 220\text{ V}$, $P \approx 4460.69\text{ W}$) para producir una caída exacta de **3.00%** igual al límite de **3.0%**, además de corriente exacta de **20.00 A** en **14 AWG** (ampacidad máxima $20\text{ A}$).
* **Resultado esperado:** El sistema debe aprobar la condición de igualdad ($\le 3.00\%$ y $\le 20\text{ A}$).
* **Resultado observado:** La evaluación marca **Cumple** en ambos criterios de borde.

### Caso 3: Entrada Inválida y Situación Excepcional
* **Entradas:**
  1. Tensión igual a `0` o negativa (`-120 V`), o texto no numérico en la GUI.
  2. Comparación con menos de 3 conductores.
  3. Línea extrema ($V = 120\text{ V}$, $P = 6000\text{ W}$, $L = 500\text{ m}$ en **14 AWG**) donde $\Delta V > V$.
* **Resultado esperado:** El programa no se bloquea ni arroja divisiones por cero; lanza `ValueError` controlado (mostrando alerta en la GUI) y limita la tensión en la carga a $0.0\text{ V}$ en el caso extremo.
* **Resultado observado:** Manejo seguro de excepciones y protección de límites físicos.

---

## 5. Declaración de Uso de Inteligencia Artificial (Requisito 10)
* **Herramienta utilizada:** Asistente de programación con IA (Gemini / Antigravity) para el diseño del mockup de interfaz, la estructuración modular orientada a objetos en Python y la redacción de las pruebas unitarias.
* **Revisión y validación:** Se verificaron manualmente los valores extraídos de las tablas oficiales NTC 2050 (**Tabla 310.15(B)(16)** y **Tabla 8** hasta calibre 1/0), se comprobaron las fórmulas eléctricas ($I=P/V$, $R_{\text{bucle}}=2 \cdot L \cdot R_{\text{km}}/1000$, $\Delta V = I \cdot R$, $P_{\text{loss}} = I^2 \cdot R$) y se validaron los tres casos de prueba (normal, límite e inválido).
