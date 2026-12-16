import unittest
from almagest import Inventario, ProcesadorMovimientos, EstrategiaEntrada

class PruebasIntegracionCI(unittest.TestCase):
    def test_10_stock_inicial_invalido(self):
        for stock in (-1, 1.5, True, None):
            with self.subTest(stock=stock):
                inv = Inventario({'MAT-001': stock})
                p = ProcesadorMovimientos(inv)
                with self.assertRaisesRegex(ValueError, 'Stock inicial invalido'):
                    p.procesar('MAT-001', 2, EstrategiaEntrada())
                self.assertEqual(inv.existencias, {'MAT-001': stock})
                self.assertEqual(inv.historial, [])

    def test_11_entrada_desde_cero(self):
        inv = Inventario({'MAT-001': 0})
        p = ProcesadorMovimientos(inv)
        self.assertEqual(p.procesar('MAT-001', 2, EstrategiaEntrada()), 2)
        self.assertEqual(inv.existencias, {'MAT-001': 2})
        self.assertEqual(inv.historial[0]['anterior'], 0)
        self.assertEqual(len(inv.historial), 1)
