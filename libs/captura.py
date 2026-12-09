import math
import time

import psutil


def capturar_muestra_procesos():
    muestra = {}
    for proceso in psutil.process_iter(
        attrs=["pid", "name", "create_time"]
    ):
        try:
            info = proceso.info
            pid = info["pid"]
            creacion = info["create_time"]
            if pid is None or creacion is None:
                continue

            nombre = info["name"] or "Desconocido"
            if nombre.casefold() in {"idle", "system idle process"}:
                continue

            tiempos_cpu = proceso.cpu_times()
        except (
            psutil.NoSuchProcess,
            psutil.AccessDenied,
            psutil.ZombieProcess,
        ):
            continue

        clave = (pid, creacion)
        muestra[clave] = {
            "pid": pid,
            "creacion": creacion,
            "nombre": nombre,
            "cpu_acumulado": tiempos_cpu.user + tiempos_cpu.system,
        }

    return muestra


def capturar_procesos_reales(limite=10, intervalo=1.0, capturas=10):
    if isinstance(limite, bool) or not isinstance(limite, int):
        raise TypeError("limite debe ser un entero")
    if limite <= 0:
        raise ValueError("limite debe ser mayor que cero")
    if isinstance(intervalo, bool) or not isinstance(intervalo, (int, float)):
        raise TypeError("intervalo debe ser un número")
    if not math.isfinite(intervalo) or intervalo <= 0:
        raise ValueError("intervalo debe ser un número finito mayor que cero")
    if isinstance(capturas, bool) or not isinstance(capturas, int):
        raise TypeError("capturas debe ser un entero")
    if capturas < 2:
        raise ValueError("capturas debe ser al menos 2 para calcular ráfagas")

    candidatos = {}
    entradas_por_proceso = {}
    cola_de_listos = []
    inicio_primera_muestra = None

    for indice_captura in range(capturas):
        muestra = capturar_muestra_procesos()

        instante_muestra = time.monotonic()
        if inicio_primera_muestra is None:
            inicio_primera_muestra = instante_muestra
        instante_ms = round(
            (instante_muestra - inicio_primera_muestra) * 1000
        )

        rafagas_nuevas = []
        for clave, proceso_actual in muestra.items():
            candidato_anterior = candidatos.get(clave)
            if candidato_anterior is None:
                proceso_actual["llegada"] = instante_ms
                continue

            diferencia_cpu = (
                proceso_actual["cpu_acumulado"]
                - candidato_anterior["cpu_acumulado"]
            )
            rafaga_ms = round(diferencia_cpu * 1000)

            if rafaga_ms > 0:
                entrada_existente = entradas_por_proceso.get(clave)
                if entrada_existente is not None:
                    entrada_existente["rafaga"] += rafaga_ms
                else:
                    rafagas_nuevas.append(
                        {
                            "pid": proceso_actual["pid"],
                            "creacion": proceso_actual["creacion"],
                            "nombre": proceso_actual["nombre"],
                            "rafaga": rafaga_ms,
                            "llegada": candidato_anterior["llegada"],
                        }
                    )

            proceso_actual["llegada"] = candidato_anterior["llegada"]

        rafagas_nuevas.sort(
            key=lambda entrada: (
                -entrada["rafaga"],
                entrada["pid"],
                entrada["creacion"],
            )
        )
        
        for entrada in rafagas_nuevas[:limite]:
            clave = (entrada["pid"], entrada["creacion"])
            cola_de_listos.append(entrada)
            entradas_por_proceso[clave] = entrada

        candidatos = muestra

        if indice_captura < capturas - 1:
            time.sleep(intervalo)

    return cola_de_listos
