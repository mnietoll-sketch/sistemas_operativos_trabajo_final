import unittest
from unittest.mock import patch

from libs.planificador import planificador


class PlanificadorTests(unittest.TestCase):
    def setUp(self):
        self.procesos = [
            {
                "pid": 101,
                "creacion": 1.0,
                "nombre": "A",
                "llegada": 0,
                "rafaga": 5,
            },
            {
                "pid": 102,
                "creacion": 2.0,
                "nombre": "B",
                "llegada": 1,
                "rafaga": 3,
            },
            {
                "pid": 103,
                "creacion": 3.0,
                "nombre": "C",
                "llegada": 2,
                "rafaga": 1,
            },
        ]

    def test_fcfs(self):
        gantt, espera = planificador(self.procesos, "FCFS")
        self.assertEqual(
            gantt,
            [((101, 1.0), 0, 5), ((102, 2.0), 5, 8), ((103, 3.0), 8, 9)],
        )
        self.assertAlmostEqual(espera, 10 / 3)

    def test_sjf_no_expropiativo(self):
        gantt, espera = planificador(self.procesos, "SJF")
        self.assertEqual(
            gantt,
            [((101, 1.0), 0, 5), ((103, 3.0), 5, 6), ((102, 2.0), 6, 9)],
        )
        self.assertAlmostEqual(espera, 8 / 3)

    def test_round_robin(self):
        gantt, espera = planificador(self.procesos, "RR", quantum=2)
        self.assertEqual(
            gantt,
            [
                ((101, 1.0), 0, 2),
                ((102, 2.0), 2, 4),
                ((103, 3.0), 4, 5),
                ((101, 1.0), 5, 7),
                ((102, 2.0), 7, 8),
                ((101, 1.0), 8, 9),
            ],
        )
        self.assertAlmostEqual(espera, 10 / 3)

    def test_lista_vacia(self):
        self.assertEqual(planificador([], "FCFS"), ([], 0.0))

    def test_datos_invalidos(self):
        with self.assertRaises(ValueError):
            planificador(
                [{
                    "pid": 101,
                    "creacion": 1.0,
                    "nombre": "A",
                    "llegada": 0,
                    "rafaga": -1,
                }],
                "FCFS",
            )

    def test_quantum_invalido(self):
        with self.assertRaises(ValueError):
            planificador(self.procesos, "RR", quantum=0)

    def test_rafaga_cero(self):
        procesos = [{
            "pid": 101,
            "creacion": 1.0,
            "nombre": "A",
            "llegada": 3,
            "rafaga": 0,
            "boletos": 1,
        }]
        self.assertEqual(planificador(procesos, "FCFS"), ([], 0.0))
        self.assertEqual(planificador(procesos, "SJF"), ([], 0.0))
        self.assertEqual(planificador(procesos, "RR", 2), ([], 0.0))
        self.assertEqual(planificador(procesos, "LOTTERY"), ([], 0.0))

    def test_rafaga_cero_espera_su_turno_en_todos_los_planificadores(self):
        procesos = [
            {
                "pid": 102,
                "creacion": 2.0,
                "nombre": "B",
                "llegada": 0,
                "rafaga": 2,
                "boletos": 1,
            },
            {
                "pid": 101,
                "creacion": 1.0,
                "nombre": "A",
                "llegada": 1,
                "rafaga": 0,
                "boletos": 1,
            },
        ]
        resultados = [
            planificador(procesos, "FCFS"),
            planificador(procesos, "SJF"),
            planificador(procesos, "RR", quantum=2),
        ]
        with patch(
            "libs.planificador.random.uniform",
            side_effect=[0.5, 0.5, 0.5],
        ):
            resultados.append(planificador(procesos, "LOTTERY", quantum=1))

        for gantt, espera in resultados:
            self.assertEqual(espera, 0.5)
            self.assertTrue(all(segmento[0][0] != 101 for segmento in gantt))

    @patch("libs.planificador.random.uniform", side_effect=[1.5, 0, 0.5])
    def test_lottery_rafaga_cero_espera_a_ser_seleccionada(self, _):
        procesos = [
            {
                "pid": 101,
                "creacion": 1.0,
                "nombre": "A",
                "llegada": 0,
                "rafaga": 0,
                "boletos": 1,
            },
            {
                "pid": 102,
                "creacion": 2.0,
                "nombre": "B",
                "llegada": 0,
                "rafaga": 2,
                "boletos": 1,
            },
        ]

        gantt, espera = planificador(procesos, "LOTTERY", quantum=1)

        self.assertEqual(gantt, [((102, 2.0), 0, 1), ((102, 2.0), 1, 2)])
        self.assertEqual(espera, 0.5)


if __name__ == "__main__":
    unittest.main()
