from abc import ABC, abstractmethod
from datetime import datetime, timezone
from dataclasses import dataclass, field

class EstrategiaMovimiento(ABC):
    @abstractmethod
    def ejecutar(self, stock: int, cantidad: int) -> int:
        pass

class EstrategiaEntrada(EstrategiaMovimiento):
    def ejecutar(self, stock, cantidad):
        return stock + cantidad

class EstrategiaSalida(EstrategiaMovimiento):
    def ejecutar(self, stock, cantidad):
        if cantidad > stock:
            raise ValueError('Stock insuficiente')
        return stock - cantidad

@dataclass
class Inventario:
    existencias: dict = field(default_factory=dict)
    historial: list = field(default_factory=list)

    def historial_completo(self) -> list[dict]:
        """Devuelve todas las operaciones aceptadas en orden de registro."""
        return [fila.copy() for fila in self.historial]

    def historial_de(self, material: str) -> list[dict]:
        """Consulta los movimientos aceptados en orden de registro."""
        if (not isinstance(material, str) or not material
                or material not in self.existencias):
            raise ValueError('Material no registrado')
        # Cada movimiento contiene solo cadenas y enteros.
        return [fila.copy() for fila in self.historial if fila['material'] == material]


class ProcesadorMovimientos:
    def __init__(self, inventario, *, responsable="sistema"):
        if not isinstance(responsable, str) or not responsable.strip():
            raise ValueError('Responsable invalido')
        self.responsable = responsable.strip()
        self.inventario = inventario
    def _validar_solicitud(self, material, cantidad, estrategia):
        if (not isinstance(material, str) or not material
                or material not in self.inventario.existencias):
            raise ValueError('Material no registrado')
        if type(cantidad) is not int or cantidad <= 0:
            raise ValueError('La cantidad debe ser un entero positivo')
        if not isinstance(estrategia, EstrategiaMovimiento):
            raise TypeError('Estrategia no valida')

    def _validar_resultado(self, stock_nuevo):
        if type(stock_nuevo) is not int or stock_nuevo < 0:
            raise ValueError("Resultado de estrategia invalido")

    def _registrar_movimiento(self, material, cantidad, estrategia,
                              stock_actual, stock_nuevo):
        movimiento = {
            'fecha': datetime.now(timezone.utc).isoformat(),
            'responsable': self.responsable,
            'material': material,
            'tipo': type(estrategia).__name__,
            'cantidad': cantidad,
            'anterior': stock_actual,
            'nuevo': stock_nuevo,
        }
        self.inventario.existencias[material] = stock_nuevo
        self.inventario.historial.append(movimiento)

    def procesar(self, material, cantidad, estrategia):
        self._validar_solicitud(material, cantidad, estrategia)
        stock_actual = self.inventario.existencias[material]
        if type(stock_actual) is not int or stock_actual < 0:
            raise ValueError('Stock inicial invalido')
        stock_nuevo = estrategia.ejecutar(stock_actual, cantidad)
        self._validar_resultado(stock_nuevo)
        self._registrar_movimiento(material, cantidad, estrategia,
                                   stock_actual, stock_nuevo)
        return stock_nuevo
