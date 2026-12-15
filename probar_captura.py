import argparse

from libs.captura import capturar_procesos_reales


def main():
    parser = argparse.ArgumentParser(
        description="Prueba la captura de procesos sin ejecutar main.py."
    )
    parser.add_argument("--limite", type=int, default=8)
    parser.add_argument("--intervalo", type=float, default=1.0)
    parser.add_argument("--capturas", type=int, default=3)
    args = parser.parse_args()

    print(
        f"Capturando {args.capturas} muestras "
        f"cada {args.intervalo:g} s "
        f"con un límite de {args.limite:g}..."
    )
    cola = capturar_procesos_reales(
        limite=args.limite,
        intervalo=args.intervalo,
        capturas=args.capturas,
    )

    if not cola:
        print("No se observaron ráfagas positivas en esta ejecución.")
        return

    print(f"\nCola de listos ({len(cola)} entradas):")
    for indice, proceso in enumerate(cola, start=1):
        print(
            f"{indice}. PID: {proceso['pid']} | "
            f"Proceso: {proceso['nombre']} | "
            f"Ráfaga: {proceso['rafaga']} ms | "
            f"Llegada: {proceso['llegada']} ms"
        )


if __name__ == "__main__":
    main()