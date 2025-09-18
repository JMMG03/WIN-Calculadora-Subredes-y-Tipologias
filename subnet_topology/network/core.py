# subnet_topology/network/core.py
from __future__ import annotations

from dataclasses import dataclass
from typing import List, Tuple


@dataclass(slots=True)
class IPv4Address:
    """Representa una dirección IPv4 y su máscara en notación CIDR.

    Atributos:
        ip_octets: Lista de 4 enteros (0-255) que representan la IP.
        cidr: Máscara en formato CIDR (0-32).

    Ejemplo:
        >>> ip = IPv4Address("192.168.1.50", 24)
        >>> ip.get_network_address()
        '192.168.1.0'
    """

    ip_octets: List[int]
    cidr: int

    def __init__(self, ip_str: str, cidr: int) -> None:
        """Inicializa y valida la IP y el CIDR.

        Args:
            ip_str: Dirección IP en formato 'A.B.C.D'.
            cidr: Máscara en formato CIDR (0-32).

        Raises:
            ValueError: Si la IP o el CIDR no son válidos.
        """
        octets = self._parse_ip(ip_str)
        self._validate_cidr(cidr)
        self.ip_octets = octets
        self.cidr = cidr

    # -------------------------
    # Métodos públicos pedidos
    # -------------------------

    def to_binary(self) -> str:
        """Devuelve la IP en binario (32 bits, con puntos entre octetos).

        Returns:
            Cadena tipo '11000000.10101000.00000001.00110010'.
        """
        return ".".join(f"{o:08b}" for o in self.ip_octets)

    def get_network_address(self) -> str:
        """Calcula la dirección de red aplicando la máscara CIDR.

        Returns:
            Dirección de red en formato 'A.B.C.D'.
        """
        ip_int = self._octets_to_int(self.ip_octets)
        mask = self._cidr_to_mask(self.cidr)
        network = ip_int & mask
        return self._int_to_dotted(network)

    def get_broadcast_address(self) -> str:
        """Calcula la dirección de broadcast de la subred.

        Returns:
            Dirección de broadcast en formato 'A.B.C.D'.
        """
        ip_int = self._octets_to_int(self.ip_octets)
        mask = self._cidr_to_mask(self.cidr)
        inv_mask = self._invert_mask(mask)
        broadcast = ip_int & mask | inv_mask
        return self._int_to_dotted(broadcast)

    def get_host_range(self) -> Tuple[str, str]:
        """Devuelve el rango de hosts válidos (primero, último).

        Regla especial:
            Para /31 y /32, no hay hosts válidos → rango vacío ('', '').

        Returns:
            Tupla (primer_host, ultimo_host). Vacía si no hay hosts.
        """
        if self.cidr >= 31:
            return ("", "")
        net_int = self._octets_to_int(self._dotted_to_octets(self.get_network_address()))
        bcast_int = self._octets_to_int(self._dotted_to_octets(self.get_broadcast_address()))
        first = net_int + 1
        last = bcast_int - 1
        return (self._int_to_dotted(first), self._int_to_dotted(last))

    def get_number_of_hosts(self) -> int:
        """Devuelve el número de hosts válidos de la subred.

        Fórmula:
            max(0, 2**(32-cidr) - 2)
            Para /31 y /32 → 0.

        Returns:
            Número de hosts (int).
        """
        raw = (1 << (32 - self.cidr)) if self.cidr <= 32 else 0
        hosts = raw - 2
        if self.cidr >= 31:
            return 0
        return max(0, hosts)

    # -------------------------
    # Utilidades de validación
    # -------------------------

    @staticmethod
    def validate_ip_str(ip_str: str) -> bool:
        """Valida una IP en formato string.

        Args:
            ip_str: IP tipo 'A.B.C.D'.

        Returns:
            True si es válida, False si no.
        """
        try:
            IPv4Address._parse_ip(ip_str)
            return True
        except ValueError:
            return False

    # -------------------------
    # Métodos internos auxiliares
    # -------------------------

    @staticmethod
    def _parse_ip(ip_str: str) -> List[int]:
        parts = ip_str.strip().split(".")
        if len(parts) != 4:
            raise ValueError(f"IP inválida: '{ip_str}' (deben ser 4 octetos)")
        octets: List[int] = []
        for idx, p in enumerate(parts):
            if p == "":
                raise ValueError(f"Octeto vacío en posición {idx+1} de '{ip_str}'")
            if not p.isdigit():
                raise ValueError(f"Octeto no numérico '{p}' en '{ip_str}'")
            val = int(p)
            if val < 0 or val > 255:
                raise ValueError(f"Octeto fuera de rango (0-255): '{p}' en '{ip_str}'")
            octets.append(val)
        return octets

    @staticmethod
    def _validate_cidr(cidr: int) -> None:
        if not isinstance(cidr, int):
            raise ValueError("CIDR debe ser un entero.")
        if cidr < 0 or cidr > 32:
            raise ValueError("CIDR fuera de rango (0-32).")

    @staticmethod
    def _octets_to_int(octets: List[int]) -> int:
        res = 0
        for o in octets:
            res = (res << 8) | o
        return res

    @staticmethod
    def _int_to_dotted(value: int) -> str:
        return ".".join(str((value >> (8 * i)) & 0xFF) for i in (3, 2, 1, 0))

    @staticmethod
    def _dotted_to_octets(ip_str: str) -> List[int]:
        return [int(x) for x in ip_str.split(".")]

    @staticmethod
    def _cidr_to_mask(cidr: int) -> int:
        if cidr == 0:
            return 0
        return ((1 << 32) - 1) ^ ((1 << (32 - cidr)) - 1)

    @staticmethod
    def _invert_mask(mask: int) -> int:
        return ((1 << 32) - 1) ^ mask
