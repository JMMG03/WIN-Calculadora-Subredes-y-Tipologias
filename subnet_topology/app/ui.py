# subnet_topology/app/ui.py
from __future__ import annotations

import tkinter as tk
from tkinter import messagebox
from typing import Callable, Optional, Tuple

from subnet_topology.network.core import IPv4Address


class SubnetUI(tk.Frame):
    """UI principal de la calculadora de subredes.

    Expone un callback opcional `on_after_calculate` que recibe:
        (host_range, network_addr, broadcast_addr)

    Donde:
        host_range: tupla (str, str)
        network_addr: str
        broadcast_addr: str
    """

    def __init__(self, master: tk.Misc, on_after_calculate: Optional[
        Callable[[Tuple[str, str], str, str], None]
    ] = None) -> None:
        super().__init__(master)
        self.on_after_calculate = on_after_calculate
        self._build_widgets()

    def _build_widgets(self) -> None:
        self.columnconfigure(1, weight=1)

        lbl_title = tk.Label(self, text="Calculadora de Subredes", font=("Segoe UI", 14, "bold"))
        lbl_title.grid(row=0, column=0, columnspan=3, pady=(8, 12))

        # Input IP
        tk.Label(self, text="IP:").grid(row=1, column=0, sticky="e", padx=6, pady=4)
        self.entry_ip = tk.Entry(self, width=18)
        self.entry_ip.insert(0, "192.168.1.50")  # Placeholder simple
        self.entry_ip.grid(row=1, column=1, sticky="we", padx=6, pady=4)

        # CIDR Spinbox (1-32, por requisitos; la lógica soporta /0 igualmente)
        tk.Label(self, text="CIDR:").grid(row=2, column=0, sticky="e", padx=6, pady=4)
        self.spin_cidr = tk.Spinbox(self, from_=1, to=32, width=5)
        self.spin_cidr.delete(0, "end")
        self.spin_cidr.insert(0, "24")
        self.spin_cidr.grid(row=2, column=1, sticky="w", padx=6, pady=4)

        # Botón calcular
        self.btn_calc = tk.Button(self, text="Calcular", command=self._on_calculate_clicked)
        self.btn_calc.grid(row=3, column=0, columnspan=3, pady=(8, 12))

        # Salidas
        self.lbl_net = tk.Label(self, text="Dirección de Red: ")
        self.lbl_bcast = tk.Label(self, text="Dirección de Broadcast: ")
        self.lbl_range = tk.Label(self, text="Rango de Hosts Válidos: ")
        self.lbl_hosts = tk.Label(self, text="Número de Hosts: ")

        self.lbl_net_val = tk.Label(self, text="")
        self.lbl_bcast_val = tk.Label(self, text="")
        self.lbl_range_val = tk.Label(self, text="")
        self.lbl_hosts_val = tk.Label(self, text="")

        self.lbl_net.grid(row=4, column=0, sticky="e", padx=6, pady=2)
        self.lbl_net_val.grid(row=4, column=1, sticky="w", padx=6, pady=2)

        self.lbl_bcast.grid(row=5, column=0, sticky="e", padx=6, pady=2)
        self.lbl_bcast_val.grid(row=5, column=1, sticky="w", padx=6, pady=2)

        self.lbl_range.grid(row=6, column=0, sticky="e", padx=6, pady=2)
        self.lbl_range_val.grid(row=6, column=1, sticky="w", padx=6, pady=2)

        self.lbl_hosts.grid(row=7, column=0, sticky="e", padx=6, pady=8)
        self.lbl_hosts_val.grid(row=7, column=1, sticky="w", padx=6, pady=8)

    def _on_calculate_clicked(self) -> None:
        ip_str = self.entry_ip.get().strip()
        cidr_val_str = self.spin_cidr.get().strip()
        try:
            cidr = int(cidr_val_str)
        except ValueError:
            messagebox.showerror("Error", "El CIDR debe ser un número entero.")
            return

        try:
            ipv4 = IPv4Address(ip_str, cidr)
        except ValueError as exc:
            messagebox.showerror("Error de entrada", str(exc))
            return

        # Cálculos
        net = ipv4.get_network_address()
        bcast = ipv4.get_broadcast_address()
        host_range = ipv4.get_host_range()
        hosts = ipv4.get_number_of_hosts()

        # Poblar labels
        self.lbl_net_val.config(text=net)
        self.lbl_bcast_val.config(text=bcast)
        if host_range == ("", ""):
            self.lbl_range_val.config(text="—")
        else:
            self.lbl_range_val.config(text=f"{host_range[0]} – {host_range[1]}")
        self.lbl_hosts_val.config(text=str(hosts))

        # Avisar a la topología (Fase 3)
        if self.on_after_calculate is not None:
            self.on_after_calculate(host_range, net, bcast)
