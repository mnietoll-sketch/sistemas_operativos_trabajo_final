import math
import re
from datetime import datetime
from pathlib import Path

import matplotlib.pyplot as plt

_ANCHO_MAXIMO_GANTT = 80


def _formatear_valor(valor):
    if isinstance(valor, (int, float)) and not isinstance(valor, bool):
        return f"{valor:g}"
    return str(valor)


def _validar_gantt(gantt):
    if not isinstance(gantt, list):
        raise TypeError("gantt debe ser una lista de intervalos")

    fin_anterior = 0
    for indice, segmento in enumerate(gantt):
        if not isinstance(segmento, tuple) or len(segmento) != 3:
            raise ValueError(
                f"el intervalo en la posición {indice} debe tener "
                "el formato ((pid, creacion), inicio, fin)"
            )

        identidad, inicio, fin = segmento
        if not isinstance(identidad, tuple) or len(identidad) != 2:
            raise ValueError(
                f"la identidad del intervalo {indice} debe ser (pid, creacion)"
            )
        pid, creacion = identidad
        if isinstance(pid, bool) or not isinstance(pid, int):
            raise TypeError(f"el PID del intervalo {indice} debe ser un entero")
        if (
            isinstance(creacion, bool)
            or not isinstance(creacion, (int, float))
        ):
            raise TypeError(
                f"la fecha de creacion del intervalo {indice} debe ser numérica"
            )
        if not math.isfinite(creacion):
            raise ValueError(
                f"la fecha de creacion del intervalo {indice} debe ser finita"
            )

        for campo, valor in (("inicio", inicio), ("fin", fin)):
            if isinstance(valor, bool) or not isinstance(valor, (int, float)):
                raise TypeError(f"{campo} del intervalo {indice} debe ser numérico")
            if not math.isfinite(valor):
                raise ValueError(f"{campo} del intervalo {indice} debe ser finito")
        if inicio < 0 or fin <= inicio:
            raise ValueError(
                f"el intervalo {indice} debe tener inicio no negativo y fin mayor"
            )
        if inicio < fin_anterior:
            raise ValueError("los intervalos del Gantt no pueden superponerse")

        fin_anterior = fin


def _agrupar_segmentos_gantt(segmentos, anchos):
    grupos = []
    grupo_actual = []

    def excede_ancho(grupo):
        segmentos_grupo = [segmento for segmento, _ in grupo]
        anchos_grupo = [ancho for _, ancho in grupo]
        ancho_diagrama = sum(ancho + 3 for ancho in anchos_grupo) + 1
        tiempos = [_formatear_valor(segmentos_grupo[0][1])]
        tiempos.extend(
            _formatear_valor(segmento[2]) for segmento in segmentos_grupo
        )
        ancho_tiempos = len("Tiempo (ms): ") + sum(map(len, tiempos))
        ancho_tiempos += 4 * (len(tiempos) - 1)
        return max(ancho_diagrama, ancho_tiempos) > _ANCHO_MAXIMO_GANTT

    for segmento, ancho in zip(segmentos, anchos):
        grupo_candidato = grupo_actual + [(segmento, ancho)]
        if grupo_actual and excede_ancho(grupo_candidato):
            grupos.append(grupo_actual)
            grupo_actual = [(segmento, ancho)]
        else:
            grupo_actual = grupo_candidato
    if grupo_actual:
        grupos.append(grupo_actual)
    return grupos


def _guardar_grafico(fig, titulo):
    carpeta = Path(__file__).resolve().parent.parent / "img"
    carpeta.mkdir(parents=True, exist_ok=True)
    nombre = re.sub(r"[^\w.-]+", "_", titulo.strip()).strip("._")
    ruta = carpeta / f"{nombre or 'grafico'}.png"
    numero = 2
    while ruta.exists():
        ruta = carpeta / f"{nombre or 'grafico'}_{numero}.png"
        numero += 1
    fig.savefig(ruta, bbox_inches="tight")
    print(f"Grafico guardado en: {ruta}")


def visualizar_cola_listos(lista):
    if isinstance(lista, (str, bytes)) or not isinstance(lista, (list, tuple)):
        raise TypeError("lista debe ser una lista o tupla de procesos")
    print("Cola de listos")
    if not lista:
        print("No hay procesos para mostrar.")
        return

    columnas = (
        ("PID", "pid"),
        ("Creacion", "creacion"),
        ("Nombre", "nombre"),
        ("Llegada (ms)", "llegada"),
        ("Rafaga (ms)", "rafaga"),
    )
    filas = []
    for indice, proceso in enumerate(lista):
        if not isinstance(proceso, dict):
            raise TypeError(
                f"el proceso en la posición {indice} debe ser un diccionario"
            )
        for _, campo in columnas:
            if campo not in proceso:
                raise ValueError(
                    f"el proceso en la posición {indice} no tiene el campo {campo!r}"
                )
        filas.append(
            [
                _formatear_valor(proceso[campo])
                for _, campo in columnas
            ]
        )

    anchos = [
        max(len(titulo), *(len(fila[indice]) for fila in filas))
        for indice, (titulo, _) in enumerate(columnas)
    ]
    encabezado = " | ".join(
        titulo.ljust(anchos[indice])
        for indice, (titulo, _) in enumerate(columnas)
    )
    separador = "-+-".join("-" * ancho for ancho in anchos)
    print(encabezado)
    print(separador)
    for fila in filas:
        print(
            " | ".join(
                valor.ljust(anchos[indice])
                for indice, valor in enumerate(fila)
            )
        )


def visualizar_gantt(gantt):
    _validar_gantt(gantt)
    lineas_salida = ["Diagrama de Gantt"]
    if not gantt:
        lineas_salida.append("No hay intervalos de ejecucion para mostrar.")
        print("\n".join(lineas_salida))
        return

    etiquetas_proceso = {}
    segmentos = []
    fin_anterior = 0
    for identidad, inicio, fin in gantt:
        if identidad not in etiquetas_proceso:
            etiquetas_proceso[identidad] = f"P{len(etiquetas_proceso) + 1}"
        etiqueta = etiquetas_proceso[identidad]
        if inicio > fin_anterior:
            segmentos.append(("OCIO", fin_anterior, inicio))
        segmentos.append((etiqueta, inicio, fin))
        fin_anterior = fin

    duracion_total = segmentos[-1][2] - segmentos[0][1]
    escala = 60 / duracion_total
    anchos = [
        max(len(etiqueta), round((fin - inicio) * escala))
        for etiqueta, inicio, fin in segmentos
    ]
    for grupo in _agrupar_segmentos_gantt(segmentos, anchos):
        segmentos_grupo = [segmento for segmento, _ in grupo]
        anchos_grupo = [ancho for _, ancho in grupo]
        borde = "+" + "+".join(
            "-" * (ancho + 2) for ancho in anchos_grupo
        ) + "+"
        linea_etiquetas = "|" + "|".join(
            " " + segmento[0].center(anchos_grupo[indice]) + " "
            for indice, segmento in enumerate(segmentos_grupo)
        ) + "|"
        tiempos = [_formatear_valor(segmentos_grupo[0][1])]
        tiempos.extend(
            _formatear_valor(segmento[2]) for segmento in segmentos_grupo
        )
        lineas_salida.extend(
            [
                borde,
                linea_etiquetas,
                borde,
                "Tiempo (ms): " + " -> ".join(tiempos),
                "",
            ]
        )

    for identidad, etiqueta in etiquetas_proceso.items():
        lineas_salida.append(
            f"{etiqueta} = PID {identidad[0]}, "
            f"creacion {identidad[1]:g}"
        )
    print("\n".join(lineas_salida))


def visualizar_gantt_grafico(
    gantt,
    titulo="Diagrama de Gantt de CPU",
    display=True,
):
    _validar_gantt(gantt)
    if not gantt:
        print("No hay intervalos de ejecucion para graficar.")
        return

    hora_generacion = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    titulo = f"{titulo} - {hora_generacion}"

    etiquetas_proceso = {}
    bloques_por_etiqueta = {}
    bloques_ocio = []
    fin_anterior = 0

    for identidad, inicio, fin in gantt:
        if identidad not in etiquetas_proceso:
            etiqueta = f"P{len(etiquetas_proceso) + 1}"
            etiquetas_proceso[identidad] = etiqueta
            bloques_por_etiqueta[etiqueta] = []
        etiqueta = etiquetas_proceso[identidad]

        if inicio > fin_anterior:
            bloques_ocio.append((fin_anterior, inicio - fin_anterior))

        bloques_por_etiqueta[etiqueta].append((inicio, fin - inicio))
        fin_anterior = fin

    etiquetas = list(bloques_por_etiqueta.keys())
    tiene_ocio = len(bloques_ocio) > 0
    filas = etiquetas + (["OCIO"] if tiene_ocio else [])

    fig, ax = plt.subplots(figsize=(10, max(4, 0.75 * len(filas) + 1.5)))
    cmap = plt.get_cmap("tab10")

    for indice, etiqueta in enumerate(etiquetas):
        ax.broken_barh(
            bloques_por_etiqueta[etiqueta],
            (indice - 0.35, 0.7),
            facecolors=cmap(indice % 10),
            edgecolors="black",
            linewidth=0.8,
        )

    if tiene_ocio:
        indice_ocio = len(etiquetas)
        ax.broken_barh(
            bloques_ocio,
            (indice_ocio - 0.35, 0.7),
            facecolors="#e5e7eb",
            edgecolors="#6b7280",
            hatch="//",
            linewidth=0.8,
        )

    ax.set_yticks(range(len(filas)))
    ax.set_yticklabels(filas)
    ax.invert_yaxis()
    ax.set_xlabel("Tiempo (ms)")
    ax.set_ylabel("Segmento")
    ax.set_title(titulo)
    ax.grid(axis="x", linestyle="--", alpha=0.5)

    plt.tight_layout()
    _guardar_grafico(fig, titulo)
    if display:
        plt.show()