from typing import List, Tuple, Optional
from datetime import date
from models.pedido import PedidoCompra, DetallePedido, EstadoPedido

_db_pedidos: dict[int, PedidoCompra] = {}
_next_ped_id = 1
_next_det_id = 1


def crear_pedido(id_proveedor: int, id_usuario: int, id_bodega_destino: int,
                 items: List[Tuple[int, int, float]],
                 fecha_esperada: date = None,
                 observaciones: str = None) -> PedidoCompra:
    """
    Crea un pedido de compra con sus items.
    Args:
        items: Lista de (id_producto, cantidad_solicitada, precio_unitario)
    """
    global _next_ped_id, _next_det_id
    pedido = PedidoCompra(
        id_pedido=_next_ped_id,
        id_proveedor=id_proveedor,
        id_usuario=id_usuario,
        id_bodega_destino=id_bodega_destino,
        fecha_esperada=fecha_esperada,
        observaciones=observaciones,
    )
    for id_producto, cantidad, precio in items:
        detalle = DetallePedido(
            id_detalle=_next_det_id,
            id_pedido=_next_ped_id,
            id_producto=id_producto,
            cantidad_solicitada=cantidad,
            precio_unitario=precio,
        )
        pedido.agregar_item(detalle)
        _next_det_id += 1

    _db_pedidos[_next_ped_id] = pedido
    _next_ped_id += 1
    return pedido


def confirmar_pedido(id_pedido: int) -> PedidoCompra:
    """Cambia el estado del pedido de enviado a confirmado."""
    pedido = _db_pedidos.get(id_pedido)
    if not pedido:
        raise ValueError(f"Pedido {id_pedido} no encontrado.")
    pedido.cambiar_estado(EstadoPedido.ENVIADO)
    pedido.cambiar_estado(EstadoPedido.CONFIRMADO)
    return pedido


def recibir_mercaderia(id_pedido: int,
                       cantidades_recibidas: dict[int, int]) -> PedidoCompra:
    """
    Registra la recepcion de mercaderia de un pedido.
    cantidades_recibidas: {id_producto: cantidad_recibida}
    Determina si el pedido queda parcial o completamente recibido.
    """
    pedido = _db_pedidos.get(id_pedido)
    if not pedido:
        raise ValueError(f"Pedido {id_pedido} no encontrado.")

    completo = True
    for detalle in pedido.detalles:
        recibido = cantidades_recibidas.get(detalle.id_producto, 0)
        detalle.cantidad_recibida = recibido
        if recibido < detalle.cantidad_solicitada:
            completo = False

    nuevo_estado = EstadoPedido.RECIBIDO if completo else EstadoPedido.PARCIAL
    pedido.cambiar_estado(nuevo_estado)
    return pedido


def cancelar_pedido(id_pedido: int) -> PedidoCompra:
    """Cancela un pedido que no haya sido ya recibido."""
    pedido = _db_pedidos.get(id_pedido)
    if not pedido:
        raise ValueError(f"Pedido {id_pedido} no encontrado.")
    pedido.cambiar_estado(EstadoPedido.CANCELADO)
    return pedido


def obtener_pedidos_proveedor(id_proveedor: int) -> List[PedidoCompra]:
    """Retorna todos los pedidos de un proveedor ordenados por fecha."""
    return sorted(
        [p for p in _db_pedidos.values() if p.id_proveedor == id_proveedor],
        key=lambda p: p.fecha_pedido, reverse=True,
    )
