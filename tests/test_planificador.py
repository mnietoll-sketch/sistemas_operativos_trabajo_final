import unittest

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
        }]
        self.assertEqual(planificador(procesos, "FCFS"), ([], 0.0))
        self.assertEqual(planificador(procesos, "SJF"), ([], 0.0))
        self.assertEqual(planificador(procesos, "RR", 2), ([], 0.0))


if __name__ == "__main__":
    unittest.main()
