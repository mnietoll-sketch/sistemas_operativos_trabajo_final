import argparse
import math
import os


from libs.captura import capturar_procesos_reales
from libs.planificador import planificador
from libs.visualizacion import (
    visualizar_cola_listos,
    visualizar_gantt,
    visualizar_gantt_grafico,
)

os.environ.setdefault("QT_LOGGING_RULES", "*=false")


def _leer_entero(mensaje: str) -> int:
    while True:
        try:
            return int(input(mensaje).strip())
        except ValueError:
            print("Entrada inválida: ingresa un número entero.")


def _leer_quantum_menu() -> float:
    while True:
        raw = input("Quantum en ms (Enter para 10.0): ").strip()
        if not raw:
            return 10.0
        try:
            quantum = float(raw)
        except ValueError:
            print("Entrada inválida: ingresa un número válido.")
            continue
        if not math.isfinite(quantum) or quantum <= 0:
            print("El quantum debe ser un número finito mayor que cero.")
            continue
        return quantum


def _calcular_tiempo_ocio(gantt) -> float:
    tiempo_ocio = 0.0
    fin_anterior = 0
    for _, inicio, fin in gantt:
        if inicio > fin_anterior:
            tiempo_ocio += inicio - fin_anterior
        fin_anterior = fin
    return tiempo_ocio


def _asegurar_boletos(lista, boletos_defecto: int = 10):
    for proceso in lista:
        if isinstance(proceso, dict) and "boletos" not in proceso:
            proceso["boletos"] = boletos_defecto
    return lista


def _ejecutar_algoritmo(lista, algoritmo: str, quantum: float) -> None:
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
    tiempo_total = max((fin for _, _, fin in gantt), default=0)
    tiempo_ocio = _calcular_tiempo_ocio(gantt)

    visualizar_gantt(gantt)
    print(f"Tiempo total transcurrido (incluye ocio): {tiempo_total:.2f} ms")
    print(f"Tiempo ocioso del CPU: {tiempo_ocio:.2f} ms")
    print(f"Tiempo de espera promedio: {tiempo_espera_promedio:.2f} ms")

    visualizar_gantt_grafico(
        gantt,
        titulo=f"Diagrama de Gantt - {etiqueta_alg}",
    )


def _menu_planificador(lista) -> None:
    opciones = {
        1: "FCFS",
        2: "SJF",
        3: "RR",
        4: "LOTTERY",
    }

    while True:
        print("\n--- Menú de planificadores ---")
        print("1. FCFS (First-Come, First-Served)")
        print("2. SJF (Shortest Job First)")
        print("3. RR (Round Robin)")
        print("4. LOTTERY (Lottery Scheduling)")
        print("5. Todos (FCFS, SJF, RR y LOTTERY)")
        print("0. Salir")

        opcion = _leer_entero("Selecciona una opción (int): ")

        if opcion == 0:
            print("Saliendo del menú...")
            break
        if opcion in opciones:
            algoritmo = opciones[opcion]
            quantum = (
                _leer_quantum_menu() if algoritmo in ("RR", "LOTTERY") else 10.0
            )
            _ejecutar_algoritmo(lista, algoritmo, quantum)
        elif opcion == 5:
            quantum = _leer_quantum_menu()
            for alg in ("FCFS", "SJF", "RR", "LOTTERY"):
                _ejecutar_algoritmo(lista, alg, quantum)
        else:
            print("Opción fuera de rango. Elige entre 0 y 5.")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Captura procesos y selecciona algoritmos desde un menú."
    )
    parser.add_argument("--limite", type=int, default=10)
    parser.add_argument("--intervalo", type=float, default=1.0)
    parser.add_argument("--capturas", type=int, default=10)
    parser.add_argument("--boletos", type=int, default=10)
    args = parser.parse_args(argv)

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
    _asegurar_boletos(lista, boletos_defecto=args.boletos)

    visualizar_cola_listos(lista)
    print(f"Número de procesos: {len(lista)}")

    try:
        _menu_planificador(lista)
    except (EOFError, KeyboardInterrupt):
        print("\nEntrada interrumpida. Saliendo...")


if __name__ == "__main__":
    main()
