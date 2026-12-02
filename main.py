from libs.captura import capturar_procesos_reales
from libs.planificador import planificador
from visualizacion import visualizar_cola_listos, visualizar_gantt


def main():
    lista = capturar_procesos_reales()

    gantt, tiempo_espera_promedio = planificador(
        lista,
        algoritmo="SJF",
    )

    visualizar_cola_listos(lista)
    visualizar_gantt(gantt)
    print(
        f"Tiempo de espera promedio: "
        f"{tiempo_espera_promedio:.2f} ms"
    )


if __name__ == "__main__":
    main()