import unittest
from almagest import *

class EstrategiaDefectuosa(EstrategiaMovimiento):
    def ejecutar(self, stock, cantidad):
        return -1

class PruebasAlmaGest(unittest.TestCase):
    def setUp(self):
        self.inv = Inventario({'MAT-001': 50})
        self.p = ProcesadorMovimientos(self.inv)
    def test_01_entrada(self):
        self.assertEqual(EstrategiaEntrada().ejecutar(50,20),70)
        self.assertEqual(self.p.procesar('MAT-001',20,EstrategiaEntrada()),70)
        self.assertEqual(self.inv.existencias['MAT-001'],70)
        self.assertEqual(self.inv.historial[0]['nuevo'],70)
        self.assertEqual(len(self.inv.historial),1)
    def test_02_salida_limite(self):
        self.assertEqual(EstrategiaSalida().ejecutar(50,50),0)
        self.assertEqual(self.p.procesar('MAT-001',50,EstrategiaSalida()),0)
        self.assertEqual(self.inv.existencias['MAT-001'],0)
        self.assertEqual(len(self.inv.historial),1)
        self.assertEqual(self.inv.historial[0]['nuevo'],0)
    def test_03_stock_insuficiente(self):
        with self.assertRaises(ValueError):
            EstrategiaSalida().ejecutar(50,51)
        with self.assertRaises(ValueError):
            self.p.procesar('MAT-001',51,EstrategiaSalida())
        self.assertEqual(self.inv.existencias,{'MAT-001':50})
        self.assertEqual(self.inv.historial,[])
    def test_04_datos_invalidos(self):
        for material,cantidad in [('MAT-001',0),('MAT-001',-1),('MAT-001',1.5),('MAT-001',True),('NO-EXISTE',1)]:
            with self.subTest(material=material,cantidad=cantidad):
                with self.assertRaises(ValueError):
                    self.p.procesar(material,cantidad,EstrategiaEntrada())
                self.assertEqual(self.inv.existencias,{'MAT-001':50})
                self.assertEqual(self.inv.historial,[])
    def test_05_estrategia_defectuosa(self):
        try:
            self.p.procesar('MAT-001',1,EstrategiaDefectuosa())
        except ValueError:
            rechazado = True
        else:
            rechazado = False
        self.assertEqual((rechazado,self.inv.existencias['MAT-001'],len(self.inv.historial)),(True,50,0))

if __name__ == '__main__':
    unittest.main(verbosity=2)
