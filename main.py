"""Punto de entrada principal del Analizador de Circuitos Eléctricos de Baja Tensión."""

import tkinter as tk

from gui.app import AplicacionAnalizador


def main() -> None:
    """Inicializa la ventana de Tkinter y arranca la aplicación."""
    root = tk.Tk()
    AplicacionAnalizador(root)
    root.mainloop()


if __name__ == "__main__":
    main()
