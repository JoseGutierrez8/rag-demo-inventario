from enum import Enum
from datetime import datetime, date
from typing import List


class EstadoPedido(str, Enum):
    BORRADOR    = "borrador"
    ENVIADO     = "enviado"
    CONFIRMADO  = "confirmado"
    PARCIAL     = "parcial"
    RECIBIDO    = "recibido"
    CANCELADO   = "cancelado"

    TRANSICIONES = {
        "borrador":   ["enviado",    "cancelado"],
        "enviado":    ["confirmado", "cancelado"],
        "confirmado": ["parcial",    "recibido",  "cancelado"],
        "parcial":    ["recibido",   "cancelado"],
        "recibido":   [],
        "cancelado":  [],
    }

    def puede_transicionar_a(self, nuevo_estado: "EstadoPedido") -> bool:
        permitidos = EstadoPedido.TRANSICIONES.value.get(self.value, [])
        return nuevo_estado.value in permitidos


class DetallePedido:
    """Un producto especifico dentro de una orden de compra."""

    def __init__(self, id_detalle: int, id_pedido: int, id_producto: int,
                 cantidad_solicitada: int, precio_unitario: float,
                 cantidad_recibida: int = None, observacion: str = None):
        self.id_detalle          = id_detalle
        self.id_pedido           = id_pedido
        self.id_producto         = id_producto
        self.cantidad_solicitada = cantidad_solicitada
        self.cantidad_recibida   = cantidad_recibida
        self.precio_unitario     = precio_unitario
        self.subtotal            = round(cantidad_solicitada * precio_unitario, 2)
        self.observacion         = observacion

    def pendiente_recepcion(self) -> int:
        """Retorna las unidades que aun no han sido recibidas."""
        if self.cantidad_recibida is None:
            return self.cantidad_solicitada
        return max(0, self.cantidad_solicitada - self.cantidad_recibida)

    def to_dict(self) -> dict:
        return {
            "id_detalle":          self.id_detalle,
            "id_pedido":           self.id_pedido,
            "id_producto":         self.id_producto,
            "cantidad_solicitada": self.cantidad_solicitada,
            "cantidad_recibida":   self.cantidad_recibida,
            "precio_unitario":     self.precio_unitario,
            "subtotal":            self.subtotal,
            "pendiente":           self.pendiente_recepcion(),
            "observacion":         self.observacion,
        }


class PedidoCompra:
    """
    Orden de compra emitida a un proveedor.
    Gestiona el ciclo completo desde borrador hasta recepcion de mercaderia.
    """

    def __init__(self, id_pedido: int, id_proveedor: int, id_usuario: int,
                 id_bodega_destino: int, fecha_esperada: date = None,
                 observaciones: str = None):
        self.id_pedido          = id_pedido
        self.id_proveedor       = id_proveedor
        self.id_usuario         = id_usuario
        self.id_bodega_destino  = id_bodega_destino
        self.fecha_pedido       = datetime.now()
        self.fecha_esperada     = fecha_esperada
        self.fecha_recepcion    = None
        self.estado             = EstadoPedido.BORRADOR
        self.total_estimado     = 0.0
        self.observaciones      = observaciones
        self.detalles: List[DetallePedido] = []

    def agregar_item(self, detalle: DetallePedido) -> None:
        """Agrega un item al pedido y recalcula el total."""
        self.detalles.append(detalle)
        self.total_estimado = round(sum(d.subtotal for d in self.detalles), 2)

    def cambiar_estado(self, nuevo_estado: EstadoPedido) -> None:
        """Cambia el estado del pedido validando transiciones permitidas."""
        permitidos = {
            EstadoPedido.BORRADOR:   [EstadoPedido.ENVIADO,    EstadoPedido.CANCELADO],
            EstadoPedido.ENVIADO:    [EstadoPedido.CONFIRMADO, EstadoPedido.CANCELADO],
            EstadoPedido.CONFIRMADO: [EstadoPedido.PARCIAL,    EstadoPedido.RECIBIDO, EstadoPedido.CANCELADO],
            EstadoPedido.PARCIAL:    [EstadoPedido.RECIBIDO,   EstadoPedido.CANCELADO],
            EstadoPedido.RECIBIDO:   [],
            EstadoPedido.CANCELADO:  [],
        }
        if nuevo_estado not in permitidos.get(self.estado, []):
            raise ValueError(
                f"Transicion invalida: {self.estado.value} -> {nuevo_estado.value}"
            )
        if nuevo_estado == EstadoPedido.RECIBIDO:
            self.fecha_recepcion = datetime.now()
        self.estado = nuevo_estado

    def to_dict(self) -> dict:
        return {
            "id_pedido":         self.id_pedido,
            "id_proveedor":      self.id_proveedor,
            "id_usuario":        self.id_usuario,
            "id_bodega_destino": self.id_bodega_destino,
            "fecha_pedido":      str(self.fecha_pedido),
            "fecha_esperada":    str(self.fecha_esperada) if self.fecha_esperada else None,
            "fecha_recepcion":   str(self.fecha_recepcion) if self.fecha_recepcion else None,
            "estado":            self.estado.value,
            "total_estimado":    self.total_estimado,
            "num_items":         len(self.detalles),
            "observaciones":     self.observaciones,
        }

    def __repr__(self):
        return (f"<PedidoCompra id={self.id_pedido} "
                f"proveedor={self.id_proveedor} estado={self.estado.value}>")
