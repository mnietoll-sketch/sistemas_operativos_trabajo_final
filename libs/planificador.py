import math
import random


def _validar_lista(lista, exigir_boletos=False):
    if isinstance(lista, (str, bytes)) or not isinstance(lista, (list, tuple)):
        raise TypeError("lista debe ser una secuencia de procesos")

    for indice, proceso in enumerate(lista):
        if not isinstance(proceso, dict):
            raise TypeError(f"el proceso en la posición {indice} debe ser un diccionario")
        for campo in ("pid", "creacion", "nombre", "llegada", "rafaga"):
            if campo not in proceso:
                raise ValueError(
                    f"el proceso en la posición {indice} no tiene el campo {campo!r}"
                )

        llegada = proceso["llegada"]
        rafaga = proceso["rafaga"]
        for campo, valor in (("llegada", llegada), ("rafaga", rafaga)):
            if isinstance(valor, bool) or not isinstance(valor, (int, float)):
                raise TypeError(f"{campo} debe ser un número")
            if not math.isfinite(valor):
                raise ValueError(f"{campo} debe ser finito")
            if valor < 0:
                raise ValueError(f"{campo} no puede ser negativo")

        if exigir_boletos or "boletos" in proceso:
            if "boletos" not in proceso:
                raise ValueError(
                    f"el proceso en la posición {indice} no tiene el campo 'boletos'"
                )
            boletos = proceso["boletos"]
            if isinstance(boletos, bool) or not isinstance(boletos, (int, float)):
                raise TypeError("boletos debe ser un número")
            if not math.isfinite(boletos) or boletos <= 0:
                raise ValueError("boletos debe ser un número finito mayor que cero")


def _fcfs(lista):
    gantt, fin, t = [], {}, 0
    for i in sorted(range(len(lista)), key=lambda i: lista[i]["llegada"]):
        p = lista[i]
        t = max(t, p["llegada"])
        if p["rafaga"] > 0:
            gantt.append(((p["pid"], p["creacion"]), t, t + p["rafaga"]))
        t += p["rafaga"]
        fin[i] = t
    return gantt, fin


def _sjf(lista):
    gantt, fin, t = [], {}, 0
    pendientes = list(range(len(lista)))
    while pendientes:
        listos = [i for i in pendientes if lista[i]["llegada"] <= t]
        if not listos:
            t = min(lista[i]["llegada"] for i in pendientes)
            continue
        idx = min(
            listos,
            key=lambda idx: (lista[idx]["rafaga"], lista[idx]["llegada"]),
        )
        pendientes.remove(idx)
        if lista[idx]["rafaga"] > 0:
            gantt.append(
                (
                    (lista[idx]["pid"], lista[idx]["creacion"]),
                    t,
                    t + lista[idx]["rafaga"],
                )
            )
        t += lista[idx]["rafaga"]
        fin[idx] = t
    return gantt, fin


def _round_robin(lista, quantum):
    gantt, fin, t = [], {}, 0
    restante = [p["rafaga"] for p in lista]
    pendientes = sorted(range(len(lista)), key=lambda i: lista[i]["llegada"])
    cola = []

    def encolar(hasta):
        while pendientes and lista[pendientes[0]]["llegada"] <= hasta:
            cola.append(pendientes.pop(0))

    encolar(t)
    while cola or pendientes:
        if not cola:
            t = lista[pendientes[0]]["llegada"]
            encolar(t)
        i = cola.pop(0)
        if restante[i] == 0:
            fin[i] = t
            continue
        uso = min(quantum, restante[i])
        gantt.append(
            ((lista[i]["pid"], lista[i]["creacion"]), t, t + uso)
        )
        t += uso
        restante[i] -= uso
        encolar(t)
        if restante[i]:
            cola.append(i)
        else:
            fin[i] = t
    return gantt, fin


def _lottery(lista, quantum=1, rng=None):
    if rng is None:
        rng = random

    gantt, fin, t = [], {}, 0
    restante = [p["rafaga"] for p in lista]
    pendientes = [i for i, p in enumerate(lista) if p["rafaga"] > 0]

    for i, p in enumerate(lista):
        if p["rafaga"] == 0:
            fin[i] = p["llegada"]

    while pendientes:
        listos = [i for i in pendientes if lista[i]["llegada"] <= t]
        if not listos:
            t = min(lista[i]["llegada"] for i in pendientes)
            continue

        total_boletos = sum(lista[i]["boletos"] for i in listos)
        ganador = rng.uniform(0, total_boletos)

        acumulado = 0
        elegido = listos[-1]
        for i in listos:
            acumulado += lista[i]["boletos"]
            if ganador <= acumulado:
                elegido = i
                break

        uso = min(quantum, restante[elegido])
        gantt.append(
            ((lista[elegido]["pid"], lista[elegido]["creacion"]), t, t + uso)
        )
        t += uso
        restante[elegido] -= uso

        if restante[elegido] == 0:
            fin[elegido] = t
            pendientes.remove(elegido)

    return gantt, fin

def planificador(lista, algoritmo="FCFS", quantum=10):
    algoritmos = {
        "FCFS": _fcfs,
        "SJF": _sjf,
        "RR": lambda l: _round_robin(l, quantum),
        "LOTTERY": lambda l: _lottery(l, quantum=quantum),
    }
    clave = str(algoritmo).upper()
    if clave not in algoritmos:
        raise ValueError(
            f"Algoritmo no soportado: {algoritmo!r} (use FCFS, SJF, RR o LOTTERY)"
        )
    if clave in ("RR", "LOTTERY"):
        if isinstance(quantum, bool) or not isinstance(quantum, (int, float)):
            raise TypeError("quantum debe ser un número")
        if not math.isfinite(quantum):
            raise ValueError("quantum debe ser finito")
        if quantum <= 0:
            raise ValueError("quantum debe ser mayor que cero")
    _validar_lista(lista, exigir_boletos=(clave == "LOTTERY"))
    if not lista:
        return [], 0.0

    gantt, fin = algoritmos[clave](lista)
    esperas = [fin[i] - p["llegada"] - p["rafaga"] for i, p in enumerate(lista)]
    return gantt, sum(esperas) / len(esperas)
