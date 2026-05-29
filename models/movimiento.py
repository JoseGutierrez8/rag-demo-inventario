from enum import Enum
from datetime import datetime


class TipoMovimiento(str, Enum):
    ENTRADA           = "entrada"
    SALIDA            = "salida"
    TRASLADO_ENTRADA  = "traslado_entrada"
    TRASLADO_SALIDA   = "traslado_salida"
    AJUSTE_POSITIVO   = "ajuste_positivo"
    AJUSTE_NEGATIVO   = "ajuste_negativo"

    def afecta_stock_positivo(self) -> bool:
        return self in (TipoMovimiento.ENTRADA, TipoMovimiento.TRASLADO_ENTRADA,
                        TipoMovimiento.AJUSTE_POSITIVO)

    def afecta_stock_negativo(self) -> bool:
        return self in (TipoMovimiento.SALIDA, TipoMovimiento.TRASLADO_SALIDA,
                        TipoMovimiento.AJUSTE_NEGATIVO)


class Movimiento:
    """
    Registro auditado de cada entrada, salida o traslado de inventario.
    Es el historial completo de todos los cambios de stock en el sistema.
    """

    def __init__(self, id_movimiento: int, id_producto: int, id_bodega: int,
                 id_usuario: int, tipo: TipoMovimiento, cantidad: int,
                 precio_unitario: float = None, id_proveedor: int = None,
                 id_pedido: int = None, motivo: str = None):
        if cantidad <= 0:
            raise ValueError("La cantidad del movimiento debe ser positiva.")

        self.id_movimiento   = id_movimiento
        self.id_producto     = id_producto
        self.id_bodega       = id_bodega
        self.id_usuario      = id_usuario
        self.id_proveedor    = id_proveedor
        self.id_pedido       = id_pedido
        self.tipo            = tipo
        self.cantidad        = cantidad
        self.precio_unitario = precio_unitario
        self.costo_total     = round(cantidad * precio_unitario, 2) if precio_unitario else None
        self.fecha_movimiento = datetime.now()
        self.motivo          = motivo

    def to_dict(self) -> dict:
        return {
            "id_movimiento":   self.id_movimiento,
            "id_producto":     self.id_producto,
            "id_bodega":       self.id_bodega,
            "id_usuario":      self.id_usuario,
            "id_proveedor":    self.id_proveedor,
            "id_pedido":       self.id_pedido,
            "tipo":            self.tipo.value,
            "cantidad":        self.cantidad,
            "precio_unitario": self.precio_unitario,
            "costo_total":     self.costo_total,
            "fecha":           str(self.fecha_movimiento),
            "motivo":          self.motivo,
        }

    def __repr__(self):
        return (f"<Movimiento id={self.id_movimiento} tipo={self.tipo.value} "
                f"producto={self.id_producto} cantidad={self.cantidad}>")
