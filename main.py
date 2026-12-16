import argparse
import math
import os

os.environ.setdefault("QT_LOGGING_RULES", "*=false")

from libs.captura import capturar_procesos_reales
from libs.planificador import planificador
from libs.visualizacion import (
    visualizar_cola_listos,
    visualizar_gantt,
    visualizar_gantt_grafico,
)


def _asegurar_boletos(lista, boletos_defecto=10):
    for proceso in lista:
        if isinstance(proceso, dict) and "boletos" not in proceso:
            proceso["boletos"] = boletos_defecto
    return lista


def _ejecutar_algoritmo(lista, algoritmo, quantum, verbose=False, display=False):
    if algoritmo in ("RR", "LOTTERY"):
        etiqueta_alg = f"{algoritmo} (quantum: {quantum:g} ms)"
    else:
        etiqueta_alg = algoritmo

    print(f"\nResultados de {etiqueta_alg}")

    gantt, tiempo_espera_promedio = planificador(
        lista,
        algoritmo=algoritmo,
        quantum=quantum,
    )

    if verbose:
        visualizar_gantt(gantt)
    print(f"Tiempo de espera promedio: {tiempo_espera_promedio:.2f} ms")
    if gantt or display:
        visualizar_gantt_grafico(
            gantt,
            titulo=f"Diagrama de Gantt - {etiqueta_alg}",
            display=display,
        )


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Captura procesos y los ejecuta con planificadores elegidos."
    )
    parser.add_argument("--limite", type=int, default=10)
    parser.add_argument("--intervalo", type=float, default=1.0)
    parser.add_argument("--capturas", type=int, default=10)
    parser.add_argument("--boletos", type=int, default=10)
    parser.add_argument(
        "--algoritmos",
        nargs="+",
        type=str.upper,
        choices=("FCFS", "SJF", "RR", "LOTTERY"),
        default=["SJF"],
        metavar="ALGORITMO",
        help="uno o mas algoritmos (por defecto: SJF)",
    )
    parser.add_argument(
        "--quantum",
        action="append",
        type=float,
        metavar="MS",
        help="quantum para RR y LOTTERY; puede repetirse",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="muestra el Gantt en texto",
    )
    parser.add_argument(
        "-d",
        "--display",
        action="store_true",
        help="muestra el Gantt con Matplotlib; las imagenes siempre se guardan",
    )
    args = parser.parse_args(argv)

    if args.boletos <= 0:
        parser.error("--boletos debe ser mayor que cero")
    quantums = args.quantum or [10.0]
    if any(not math.isfinite(quantum) or quantum <= 0 for quantum in quantums):
        parser.error("--quantum debe ser finito y mayor que cero")

    print(
        f"Capturando {args.capturas} muestras "
        f"cada {args.intervalo:g} s "
        f"con un limite de {args.limite}..."
    )
    lista = capturar_procesos_reales(
        limite=args.limite,
        intervalo=args.intervalo,
        capturas=args.capturas,
    )
    _asegurar_boletos(lista, boletos_defecto=args.boletos)

    visualizar_cola_listos(lista)
    print(f"Numero de procesos: {len(lista)}")
    tiempo_total_rafagas = sum(proceso["rafaga"] for proceso in lista)
    print(f"Tiempo total de rafagas: {tiempo_total_rafagas:.2f} ms")

    for algoritmo in args.algoritmos:
        quantum_values = quantums if algoritmo in ("RR", "LOTTERY") else [10.0]
        for quantum in quantum_values:
            _ejecutar_algoritmo(
                lista,
                algoritmo,
                quantum,
                verbose=args.verbose,
                display=args.display,
            )


if __name__ == "__main__":
    main()
