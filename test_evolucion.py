import unittest
from datetime import datetime, timedelta
from almagest import (Inventario, ProcesadorMovimientos,
                      EstrategiaEntrada, EstrategiaSalida)

class PruebasEvolucion(unittest.TestCase):
    def test_08_identificador_invalido(self):
        inv = Inventario({'MAT-001': 50})
        p = ProcesadorMovimientos(inv)
        for material in (['MAT-001'], {'id': 'MAT-001'}, 1, True, None, ''):
            with self.subTest(material=material):
                with self.assertRaisesRegex(ValueError, 'Material no registrado'):
                    p.procesar(material, 1, EstrategiaEntrada())
                self.assertEqual(inv.existencias, {'MAT-001': 50})
                self.assertEqual(inv.historial, [])

    def test_09_secuencia_e_historial(self):
        inv = Inventario({'MAT-001': 50, 'MAT-002': 8})
        p = ProcesadorMovimientos(inv)
        self.assertEqual(p.procesar('MAT-001', 20, EstrategiaEntrada()), 70)
        with self.assertRaisesRegex(ValueError, 'Stock insuficiente'):
            p.procesar('MAT-001', 71, EstrategiaSalida())
        self.assertEqual(p.procesar('MAT-001', 15, EstrategiaSalida()), 55)
        self.assertEqual(inv.existencias, {'MAT-001': 55, 'MAT-002': 8})
        # Verificar también los dos campos nuevos sin fijar la hora del reloj.
        filas = inv.historial_completo()
        for fila in filas:
            self.assertEqual(fila.pop('responsable'), 'sistema')
            self.assertEqual(datetime.fromisoformat(fila.pop('fecha')).utcoffset(), timedelta(0))
        self.assertEqual(filas, [
            {'material': 'MAT-001', 'tipo': 'EstrategiaEntrada',
             'cantidad': 20, 'anterior': 50, 'nuevo': 70},
            {'material': 'MAT-001', 'tipo': 'EstrategiaSalida',
             'cantidad': 15, 'anterior': 70, 'nuevo': 55},
        ])
