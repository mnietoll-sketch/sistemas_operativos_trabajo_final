import math
import random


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


def _lottery(lista, quantum=1):
    rng = random

    gantt, fin, t = [], {}, 0
    restante = [p["rafaga"] for p in lista]
    pendientes = list(range(len(lista)))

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

        if restante[elegido] == 0:
            fin[elegido] = t
            pendientes.remove(elegido)
            continue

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
    clave = algoritmo.upper()
    algoritmo_elegido = algoritmos[clave]
    if clave in ("RR", "LOTTERY"):
        if not math.isfinite(quantum) or quantum <= 0:
            raise ValueError("quantum debe ser finito y mayor que cero")
    if not lista:
        return [], 0.0

    gantt, fin = algoritmo_elegido(lista)
    esperas = [fin[i] - p["llegada"] - p["rafaga"] for i, p in enumerate(lista)]
    return gantt, sum(esperas) / len(esperas)
