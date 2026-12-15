import unittest
from contextlib import redirect_stdout
from io import StringIO

from libs.visualizacion import visualizar_cola_listos, visualizar_gantt


class VisualizacionTests(unittest.TestCase):
    def capturar_salida(self, funcion, argumento):
        salida = StringIO()
        with redirect_stdout(salida):
            funcion(argumento)
        return salida.getvalue()

    def test_visualiza_cola_de_listos(self):
        salida = self.capturar_salida(
            visualizar_cola_listos,
            [
                {
                    "pid": 42,
                    "creacion": 123.5,
                    "nombre": "proceso",
                    "llegada": 0,
                    "rafaga": 8,
                }
            ],
        )
        self.assertIn("Cola de listos", salida)
        self.assertIn("42", salida)
        self.assertIn("proceso", salida)
        self.assertIn("Llegada (ms)", salida)

    def test_visualiza_gantt_con_ocio_y_proceso_repetido(self):
        salida = self.capturar_salida(
            visualizar_gantt,
            [
                ((42, 123.5), 2, 4),
                ((43, 456.5), 4, 6),
                ((42, 123.5), 6, 8),
            ],
        )
        self.assertIn("Diagrama de Gantt", salida)
        self.assertIn("OCIO", salida)
        self.assertIn("P1", salida)
        self.assertIn("P2", salida)
        self.assertIn("0 -> 2 -> 4 -> 6 -> 8", salida)
        self.assertIn("PID 42", salida)

    def test_gantt_extenso_se_divide_en_lineas_de_hasta_80_caracteres(self):
        gantt = [
            ((pid, float(pid)), (pid - 1) * 2, pid * 2)
            for pid in range(1, 51)
        ]
        salida = self.capturar_salida(visualizar_gantt, gantt)

        self.assertGreater(salida.count("Tiempo (ms):"), 1)
        self.assertTrue(all(len(linea) <= 80 for linea in salida.splitlines()))
        self.assertIn("96 -> 98 -> 100", salida)

    def test_visualiza_gantt_vacio(self):
        salida = self.capturar_salida(visualizar_gantt, [])
        self.assertIn("No hay intervalos", salida)

    def test_rechaza_cola_invalida(self):
        with self.assertRaises(TypeError):
            self.capturar_salida(visualizar_cola_listos, None)

    def test_rechaza_intervalos_superpuestos(self):
        with self.assertRaises(ValueError):
            self.capturar_salida(
                visualizar_gantt,
                [((42, 123.5), 0, 3), ((43, 456.5), 2, 4)],
            )

    def test_rechaza_formato_gantt_invalido(self):
        with self.assertRaises(ValueError):
            self.capturar_salida(visualizar_gantt, [([42, 123.5], 0, 1)])


if __name__ == "__main__":
    unittest.main()
