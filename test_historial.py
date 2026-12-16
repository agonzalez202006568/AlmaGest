"""Criterios de aceptación de la consulta de movimientos por material."""

import unittest

from almagest import (
    EstrategiaEntrada, EstrategiaSalida, Inventario, ProcesadorMovimientos,
)


class PruebasHistorial(unittest.TestCase):
    def setUp(self):
        self.inv = Inventario({'MAT-001': 50, 'MAT-002': 8, 'MAT-003': 0})
        self.p = ProcesadorMovimientos(self.inv)
        self.p.procesar('MAT-001', 20, EstrategiaEntrada())
        self.p.procesar('MAT-002', 3, EstrategiaSalida())
        with self.assertRaises(ValueError):
            self.p.procesar('MAT-001', 71, EstrategiaSalida())
        self.p.procesar('MAT-001', 15, EstrategiaSalida())

    def test_12_filtro_orden_y_rechazo(self):
        filas = self.inv.historial_de('MAT-001')
        self.assertEqual(filas, [self.inv.historial[0], self.inv.historial[2]])
        self.assertEqual([f['nuevo'] for f in filas], [70, 55])
        self.assertEqual(len(self.inv.historial), 3)
        self.assertEqual(self.inv.existencias, {'MAT-001': 55, 'MAT-002': 5, 'MAT-003': 0})

    def test_13_registrado_sin_movimientos(self):
        self.assertEqual(self.inv.historial_de('MAT-003'), [])

    def test_14_identificador_invalido(self):
        for valor in ('NO-EXISTE', '', None, True, ['MAT-001']):
            with self.subTest(valor=valor):
                with self.assertRaisesRegex(ValueError, 'Material no registrado'):
                    self.inv.historial_de(valor)
        self.assertEqual(len(self.inv.historial), 3)

    def test_15_copia_independiente(self):
        filas = self.inv.historial_de('MAT-001')
        filas[0]['nuevo'] = 999
        filas.clear()
        self.assertEqual(self.inv.historial[0]['nuevo'], 70)
        self.assertEqual(len(self.inv.historial_de('MAT-001')), 2)
        self.assertEqual(self.inv.existencias['MAT-001'], 55)

    def test_16_historial_completo_fecha_y_autoria(self):
        from datetime import datetime, timezone

        inv = Inventario({'MAT-001': 0, 'MAT-002': 8})
        inicio = datetime.now(timezone.utc)
        ProcesadorMovimientos(inv, responsable=' op01 ').procesar(
            'MAT-001', 10, EstrategiaEntrada())
        ProcesadorMovimientos(inv, responsable='op02').procesar(
            'MAT-002', 5, EstrategiaSalida())
        filas = inv.historial_completo()
        self.assertEqual([f['responsable'] for f in filas], ['op01', 'op02'])
        self.assertEqual([f['material'] for f in filas], ['MAT-001', 'MAT-002'])
        self.assertEqual([f['cantidad'] for f in filas], [10, 5])
        self.assertEqual([f['tipo'] for f in filas], ['EstrategiaEntrada', 'EstrategiaSalida'])
        for fila in filas:
            fecha = datetime.fromisoformat(fila['fecha'])
            self.assertLessEqual(inicio, fecha)
            self.assertLessEqual(fecha, datetime.now(timezone.utc))
        filas[0]['responsable'] = 'otro'
        self.assertEqual(inv.historial[0]['responsable'], 'op01')

    def test_17_responsable_invalido(self):
        for valor in ('', '  ', True, None, 15):
            with self.subTest(valor=valor):
                with self.assertRaisesRegex(ValueError, 'Responsable invalido'):
                    ProcesadorMovimientos(self.inv, responsable=valor)
        self.assertEqual(len(self.inv.historial), 3)
