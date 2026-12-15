import argparse
import math

from libs.captura import capturar_procesos_reales
from libs.planificador import planificador
from libs.visualizacion import visualizar_cola_listos, visualizar_gantt


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Captura procesos y compara algoritmos de planificación."
    )
    parser.add_argument("--limite", type=int, default=10)
    parser.add_argument("--intervalo", type=float, default=1.0)
    parser.add_argument("--capturas", type=int, default=10)
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="mostrar los diagramas de Gantt",
    )
    parser.add_argument(
        "--algoritmos",
        nargs="+",
        type=str.upper,
        choices=("FCFS", "SJF", "RR"),
        default=["SJF"],
        metavar="ALGORITMO",
        help="algoritmos que se ejecutarán (por defecto: SJF)",
    )
    parser.add_argument(
        "--quantum",
        type=float,
        action="append",
        help="quantum en ms para Round Robin; repítelo para comparar valores",
    )
    args = parser.parse_args(argv)
    if args.quantum and "RR" not in args.algoritmos:
        parser.error("--quantum requiere incluir RR en --algoritmos")
    quantums = args.quantum or [10.0]
    if any(not math.isfinite(quantum) or quantum <= 0 for quantum in quantums):
        parser.error("cada quantum debe ser un número finito mayor que cero")

    print(
        f"Capturando {args.capturas} muestras "
        f"cada {args.intervalo:g} s "
        f"con un límite de {args.limite}..."
    )
    lista = capturar_procesos_reales(
        limite=args.limite,
        intervalo=args.intervalo,
        capturas=args.capturas,
    )

    visualizar_cola_listos(lista)
    print(f"Número de procesos: {len(lista)}")

    for algoritmo in args.algoritmos:
        quantums_algoritmo = quantums if algoritmo == "RR" else [10.0]
        for quantum in quantums_algoritmo:
            if algoritmo == "RR":
                print(f"\nResultados de RR (quantum: {quantum:g} ms)")
            else:
                print(f"\nResultados de {algoritmo}")

            gantt, tiempo_espera_promedio = planificador(
                lista,
                algoritmo=algoritmo,
                quantum=quantum,
            )
            tiempo_total = max((fin for _, _, fin in gantt), default=0)

            tiempo_ocio = 0
            fin_anterior = 0
            for _, inicio, fin in gantt:
                if inicio > fin_anterior:
                    tiempo_ocio += inicio - fin_anterior
                fin_anterior = fin

            if args.verbose:
                visualizar_gantt(gantt)
            print(
                f"Tiempo total transcurrido (incluye ocio): "
                f"{tiempo_total:.2f} ms"
            )
            print(f"Tiempo ocioso del CPU: {tiempo_ocio:.2f} ms")
            print(
                f"Tiempo de espera promedio: "
                f"{tiempo_espera_promedio:.2f} ms"
            )


if __name__ == "__main__":
    main()
