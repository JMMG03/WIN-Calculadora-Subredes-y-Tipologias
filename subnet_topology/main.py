# subnet_topology/main.py
from __future__ import annotations

import tkinter as tk
from typing import Tuple

from app.ui import SubnetUI
from app.topology import TopologyCanvas


def main() -> None:
    """Punto de entrada de la aplicación."""
    root = tk.Tk()
    root.title("Calculadora de Subredes")

    # Layout maestro: izquierda (UI) / derecha (Topología)
    root.rowconfigure(0, weight=1)
    root.columnconfigure(1, weight=1)

    topology = TopologyCanvas(root)
    topology.grid(row=0, column=1, sticky="nsew")

    def on_after_calculate(host_range: Tuple[str, str], net: str, bcast: str) -> None:
        topology.actualizar_visualizacion(host_range, net, bcast)

    ui = SubnetUI(root, on_after_calculate=on_after_calculate)
    ui.grid(row=0, column=0, sticky="nsw", padx=8, pady=8)

    root.minsize(900, 480)
    root.mainloop()


if __name__ == "__main__":
    main()
