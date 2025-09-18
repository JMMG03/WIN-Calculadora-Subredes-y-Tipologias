# subnet_topology/app/topology.py
from __future__ import annotations

import tkinter as tk
from tkinter import simpledialog, Toplevel, messagebox
from typing import Dict, List, Literal, Optional, Tuple

from subnet_topology.network.core import IPv4Address

DeviceType = Literal["PC", "R"]


class TopologyCanvas(tk.Frame):
    """Canvas interactivo para representar PCs y Routers.

    Funcionalidades:
        - Herramientas: Añadir PC, Añadir Router, Seleccionar.
        - Click en canvas (modo añadir) crea un nodo.
        - Click derecho (o pulsación larga simulada) abre diálogo para asignar IP.
        - Drag & drop para mover nodos.
        - Color:
            * Gris: sin IP
            * Verde: IP dentro del rango de hosts válido tras cálculo
            * Rojo: IP fuera de rango
    """

    def __init__(self, master: tk.Misc) -> None:
        super().__init__(master)
        self.current_tool: Literal["select", "pc", "router"] = "select"
        self.devices: Dict[int, Dict[str, object]] = {}
        self.host_range: Tuple[str, str] = ("", "")
        self.net_bcast: Tuple[str, str] = ("", "")

        self._build_toolbar()
        self._build_canvas()

        # Estado para drag
        self._drag_item: Optional[int] = None
        self._drag_dx: int = 0
        self._drag_dy: int = 0

    # --------------------------
    # Construcción UI
    # --------------------------

    def _build_toolbar(self) -> None:
        bar = tk.Frame(self)
        bar.pack(side="top", fill="x", padx=4, pady=4)

        btn_sel = tk.Button(bar, text="Seleccionar", command=lambda: self._set_tool("select"))
        btn_pc = tk.Button(bar, text="Añadir PC", command=lambda: self._set_tool("pc"))
        btn_r = tk.Button(bar, text="Añadir Router", command=lambda: self._set_tool("router"))

        btn_sel.pack(side="left", padx=4)
        btn_pc.pack(side="left", padx=4)
        btn_r.pack(side="left", padx=4)

    def _build_canvas(self) -> None:
        self.canvas = tk.Canvas(self, bg="#f5f5f7", width=560, height=420, highlightthickness=1)
        self.canvas.pack(side="top", fill="both", expand=True, padx=4, pady=4)

        # Eventos
        self.canvas.bind("<Button-1>", self._on_left_click)
        self.canvas.bind("<Button-3>", self._on_right_click)
        self.canvas.bind("<B1-Motion>", self._on_mouse_drag)
        self.canvas.bind("<ButtonRelease-1>", self._on_mouse_release)

    # --------------------------
    # Herramientas
    # --------------------------

    def _set_tool(self, tool: Literal["select", "pc", "router"]) -> None:
        self.current_tool = tool

    # --------------------------
    # Eventos ratón
    # --------------------------

    def _on_left_click(self, event: tk.Event[tk.Canvas]) -> None:
        x, y = int(event.x), int(event.y)
        if self.current_tool in ("pc", "router"):
            self._create_device(x, y, "PC" if self.current_tool == "pc" else "R")
        else:
            # Selección / inicio de drag si clic sobre nodo
            item = self._find_device_at(x, y)
            if item is not None:
                self._drag_item = item
                x0, y0, x1, y1 = self.canvas.coords(item)
                self._drag_dx = x - int((x0 + x1) / 2)
                self._drag_dy = y - int((y0 + y1) / 2)

    def _on_right_click(self, event: tk.Event[tk.Canvas]) -> None:
        item = self._find_device_at(int(event.x), int(event.y))
        if item is None:
            return
        self._open_ip_dialog(item)

    def _on_mouse_drag(self, event: tk.Event[tk.Canvas]) -> None:
        if self._drag_item is None:
            return
        cx = int(event.x) - self._drag_dx
        cy = int(event.y) - self._drag_dy
        self._move_device_center(self._drag_item, cx, cy)

    def _on_mouse_release(self, _event: tk.Event[tk.Canvas]) -> None:
        self._drag_item = None

    # --------------------------
    # Lógica de dispositivos
    # --------------------------

    def _create_device(self, x: int, y: int, kind: DeviceType) -> None:
        w, h = 80, 48
        rect = self.canvas.create_round_rectangle(x - w // 2, y - h // 2, x + w // 2, y + h // 2, radius=12, fill="#c9c9cf", outline="#61616a")
        label = self.canvas.create_text(x, y, text=kind, font=("Segoe UI", 10, "bold"))
        group = self.canvas.create_rectangle(0, 0, 0, 0)  # marcador invisible para agrupar (no dibuja)
        self.canvas.itemconfigure(group, state="hidden")

        self.devices[rect] = {
            "type": kind,
            "ip": "",  # sin IP asignada
            "label": label,
            "group": group,
        }
        # Colocar por encima el texto
        self.canvas.tag_raise(label, rect)

    def _find_device_at(self, x: int, y: int) -> Optional[int]:
        items = self.canvas.find_overlapping(x, y, x, y)
        for it in items:
            if it in self.devices:
                return it
        return None

    def _move_device_center(self, item: int, cx: int, cy: int) -> None:
        x0, y0, x1, y1 = self.canvas.coords(item)
        dx = cx - int((x0 + x1) / 2)
        dy = cy - int((y0 + y1) / 2)
        self.canvas.move(item, dx, dy)
        label_id = int(self.devices[item]["label"])
        self.canvas.move(label_id, dx, dy)

    def _open_ip_dialog(self, item: int) -> None:
        top = Toplevel(self)
        top.title("Asignar IP")
        top.transient(self.winfo_toplevel())
        top.grab_set()

        tk.Label(top, text="IP (A.B.C.D):").grid(row=0, column=0, padx=8, pady=8)
        entry = tk.Entry(top, width=18)
        entry.grid(row=0, column=1, padx=8, pady=8)

        def on_ok() -> None:
            ip_str = entry.get().strip()
            if not IPv4Address.validate_ip_str(ip_str):
                messagebox.showerror("IP inválida", "Introduzca una IP válida (A.B.C.D).")
                return
            self.devices[item]["ip"] = ip_str
            top.destroy()
            self._update_colors()

        tk.Button(top, text="Aceptar", command=on_ok).grid(row=1, column=0, padx=8, pady=8)
        tk.Button(top, text="Cancelar", command=top.destroy).grid(row=1, column=1, padx=8, pady=8)

        entry.focus_set()

    # --------------------------
    # Integración con la calculadora
    # --------------------------

    def actualizar_visualizacion(self, host_range: Tuple[str, str], network: str, broadcast: str) -> None:
        """Recibe los resultados del cálculo y actualiza los colores."""
        self.host_range = host_range
        self.net_bcast = (network, broadcast)
        self._update_colors()

    def _update_colors(self) -> None:
        for item, meta in self.devices.items():
            ip_assigned = str(meta["ip"])
            if ip_assigned == "":
                self.canvas.itemconfigure(item, fill="#c9c9cf")  # gris
                continue
            if self._ip_in_host_range(ip_assigned):
                self.canvas.itemconfigure(item, fill="#9bd39b")  # verde
            else:
                self.canvas.itemconfigure(item, fill="#e07b7b")  # rojo

    def _ip_in_host_range(self, ip_str: str) -> bool:
        if self.host_range == ("", ""):
            return False
        first, last = self.host_range
        ip_val = self._ip_to_int_safe(ip_str)
        if ip_val is None:
            return False
        return self._ip_to_int_safe(first) <= ip_val <= self._ip_to_int_safe(last)

    @staticmethod
    def _ip_to_int_safe(ip_str: str) -> Optional[int]:
        if not IPv4Address.validate_ip_str(ip_str):
            return None
        parts = [int(x) for x in ip_str.split(".")]
        val = 0
        for o in parts:
            val = (val << 8) | o
        return val


# Tk 8.6 no trae create_round_rectangle; lo añadimos si falta.
def _add_round_rectangle(canvas: tk.Canvas) -> None:
    if not hasattr(tk.Canvas, "create_round_rectangle"):
        def _create_round_rectangle(self: tk.Canvas, x1, y1, x2, y2, radius=12, **kwargs):
            points = [
                x1 + radius, y1,
                x2 - radius, y1,
                x2, y1,
                x2, y1 + radius,
                x2, y2 - radius,
                x2, y2,
                x2 - radius, y2,
                x1 + radius, y2,
                x1, y2,
                x1, y2 - radius,
                x1, y1 + radius,
                x1, y1,
            ]
            return self.create_polygon(points, smooth=True, **kwargs)
        setattr(tk.Canvas, "create_round_rectangle", _create_round_rectangle)


# Parchear al importar el módulo
_add_round_rectangle(tk.Canvas)
