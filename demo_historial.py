"""Ejemplo reproducible para HU-04, con identificadores ficticios."""
from almagest import Inventario, ProcesadorMovimientos, EstrategiaEntrada, EstrategiaSalida


def demo():
    inv = Inventario({'MAT-001': 50, 'MAT-002': 8})
    a = ProcesadorMovimientos(inv, responsable='op01')
    b = ProcesadorMovimientos(inv, responsable='op02')
    a.procesar('MAT-001', 20, EstrategiaEntrada())
    b.procesar('MAT-002', 3, EstrategiaSalida())
    try:
        b.procesar('MAT-001', 71, EstrategiaSalida())
    except ValueError as exc:
        print('Salida de 71 rechazada:', exc)
    b.procesar('MAT-001', 15, EstrategiaSalida())
    print('Fecha UTC           Material  Tipo       Cant.   Antes   Nuevo   Autor')
    for f in inv.historial_completo():
        print(f"{f['fecha'][:19]} {f['material']:9} {f['tipo'].removeprefix('Estrategia'):8}"
              f" {f['cantidad']:6} {f['anterior']:7} {f['nuevo']:7}   {f['responsable']}")
    print('Movimientos de MAT-001:', len(inv.historial_de('MAT-001')))


if __name__ == '__main__':
    demo()
