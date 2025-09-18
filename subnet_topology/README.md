# Calculadora de Subredes y Topologías (Windows, Tkinter, Python 3.11)

Aplicación de escritorio para Windows 10/11 que calcula subredes IPv4 y visualiza una topología interactiva con PCs/Routers. GUI en Tkinter, empaquetado con PyInstaller, código tipado y tests con pytest.

## Requisitos

- Python 3.11
- Windows 10/11
- (Opcional) `pytest` para ejecutar tests

## Estructura

- subnet_topology/
- app/
- ui.py # GUI de calculadora y resultados
- topology.py # Canvas interactivo (PC/Router, IP, validación por color)
- network/
- core.py # Núcleo: clase IPv4Address (bit a bit)
- tests/
- test_core.py
- test_ip_validation.py
- main.py # Punto de entrada: arma UI + Topology
- requirements.txt # vacío (pytest opcional)
- pyproject.toml # configuración pytest + mypy hints