import unittest
from almagest import Inventario, ProcesadorMovimientos, EstrategiaMovimiento

class EstrategiaResultado(EstrategiaMovimiento):
    def __init__(self, resultado):
        self.resultado = resultado
    def ejecutar(self, stock, cantidad):
        return self.resultado

class PruebasAdicionales(unittest.TestCase):
    def setUp(self):
        self.inv = Inventario({'MAT-001': 50})
        self.p = ProcesadorMovimientos(self.inv)
    def test_06_estrategia_no_valida(self):
        with self.assertRaises(TypeError):
            self.p.procesar('MAT-001', 1, object())
        self.assertEqual((self.inv.existencias, self.inv.historial), ({'MAT-001':50}, []))
    def test_07_resultado_no_entero(self):
        for valor in (1.5, True, None):
            with self.subTest(valor=valor):
                with self.assertRaises(ValueError):
                    self.p.procesar('MAT-001', 1, EstrategiaResultado(valor))
                self.assertEqual((self.inv.existencias, self.inv.historial), ({'MAT-001':50}, []))
