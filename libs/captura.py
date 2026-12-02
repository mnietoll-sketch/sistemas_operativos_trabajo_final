import math
import time

import psutil


def capturar_procesos_reales(limite=10, intervalo=1.0, capturas=10):
    if isinstance(limite, bool) or not isinstance(limite, int):
        raise TypeError("limite debe ser un entero")
    if limite <= 0:
        raise ValueError("limite debe ser mayor que cero")
    if isinstance(intervalo, bool) or not isinstance(intervalo, (int, float)):
        raise TypeError("intervalo debe ser un número")
    if not math.isfinite(intervalo) or intervalo <= 0:
        raise ValueError("intervalo debe ser un número finito mayor que cero")
