import unittest
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import call, patch

from main import main


class MainTests(unittest.TestCase):
    def test_captura_una_vez_y_ejecuta_varios_algoritmos(self):
        procesos = [{"pid": 42, "creacion": 123.5, "nombre": "proceso"}]
        gantt_fcfs = [((42, 123.5), 2, 5)]
        gantt_rr_2 = [((42, 123.5), 0, 2), ((42, 123.5), 2, 5)]
        gantt_rr_3 = [((42, 123.5), 0, 3), ((42, 123.5), 3, 5)]
        salida = StringIO()

        with (
            patch("main.capturar_procesos_reales", return_value=procesos) as captura,
            patch("main.planificador", side_effect=[
                (gantt_fcfs, 0.0),
                (gantt_rr_2, 0.0),
                (gantt_rr_3, 0.0),
            ]) as planificar,
            patch("main.visualizar_cola_listos") as visualizar_cola,
            patch("main.visualizar_gantt") as visualizar_gantt,
            redirect_stdout(salida),
        ):
            main(
                [
                    "--limite", "4",
                    "--intervalo", "0.25",
                    "--capturas", "6",
                    "-v",
                    "--algoritmos", "fcfs", "RR",
                    "--quantum", "2",
                    "--quantum", "3",
                ]
            )

        captura.assert_called_once_with(
            limite=4,
            intervalo=0.25,
            capturas=6,
        )
        visualizar_cola.assert_called_once_with(procesos)
        self.assertEqual(
            planificar.call_args_list,
            [
                call(procesos, algoritmo="FCFS", quantum=10.0),
                call(procesos, algoritmo="RR", quantum=2.0),
                call(procesos, algoritmo="RR", quantum=3.0),
            ],
        )
        visualizar_gantt.assert_has_calls(
            [call(gantt_fcfs), call(gantt_rr_2), call(gantt_rr_3)]
        )
        self.assertIn("Número de procesos: 1", salida.getvalue())
        self.assertIn("Resultados de FCFS", salida.getvalue())
        self.assertIn("Resultados de RR (quantum: 2 ms)", salida.getvalue())
        self.assertIn("Resultados de RR (quantum: 3 ms)", salida.getvalue())
        self.assertIn("Tiempo ocioso del CPU: 2.00 ms", salida.getvalue())
        self.assertIn("Tiempo ocioso del CPU: 0.00 ms", salida.getvalue())

    def test_por_defecto_mantiene_sjf(self):
        procesos = []
        with (
            patch("main.capturar_procesos_reales", return_value=procesos) as captura,
            patch("main.planificador", return_value=([], 0.0)) as planificar,
            patch("main.visualizar_cola_listos"),
            patch("main.visualizar_gantt") as visualizar_gantt,
            redirect_stdout(StringIO()),
        ):
            main([])

        captura.assert_called_once_with(
            limite=10,
            intervalo=1.0,
            capturas=10,
        )
        planificar.assert_called_once_with(
            procesos,
            algoritmo="SJF",
            quantum=10.0,
        )
        visualizar_gantt.assert_not_called()


if __name__ == "__main__":
    unittest.main()
