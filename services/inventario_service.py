from typing import List, Optional, Tuple
from models.movimiento import Movimiento, TipoMovimiento
from models.stock      import StockBodega
from models.alerta     import Alerta, TipoAlerta, NivelAlerta
from models.producto   import Producto

_db_movimientos: dict[int, Movimiento]  = {}
_db_stock: dict[Tuple[int,int], StockBodega] = {}
_next_mov_id   = 1
_next_stock_id = 1


def registrar_entrada(id_producto: int, id_bodega: int, id_usuario: int,
                      cantidad: int, precio_unitario: float,
                      id_proveedor: int = None, id_pedido: int = None,
                      motivo: str = "compra") -> Movimiento:
    """
    Registra la entrada de productos a una bodega.
    Actualiza el stock disponible en stock_bodega.
    Puede estar asociado a un proveedor o pedido de compra.
    """
    global _next_mov_id
    mov = Movimiento(
        id_movimiento=_next_mov_id,
        id_producto=id_producto, id_bodega=id_bodega,
        id_usuario=id_usuario, tipo=TipoMovimiento.ENTRADA,
        cantidad=cantidad, precio_unitario=precio_unitario,
        id_proveedor=id_proveedor, id_pedido=id_pedido, motivo=motivo,
    )
    _db_movimientos[_next_mov_id] = mov
    _next_mov_id += 1
    _actualizar_stock(id_producto, id_bodega, cantidad, positivo=True)
    return mov


def registrar_salida(id_producto: int, id_bodega: int, id_usuario: int,
                     cantidad: int, motivo: str = "venta") -> Movimiento:
    """
    Registra la salida de productos de una bodega.
    Verifica que haya stock suficiente antes de proceder.
    Lanza ValueError si el stock es insuficiente.
    """
    global _next_mov_id
    stock = _db_stock.get((id_producto, id_bodega))
    if not stock or stock.cantidad_disponible < cantidad:
        disp = stock.cantidad_disponible if stock else 0
        raise ValueError(
            f"Stock insuficiente en bodega {id_bodega}. "
            f"Disponible: {disp}, Requerido: {cantidad}"
        )
    mov = Movimiento(
        id_movimiento=_next_mov_id,
        id_producto=id_producto, id_bodega=id_bodega,
        id_usuario=id_usuario, tipo=TipoMovimiento.SALIDA,
        cantidad=cantidad, motivo=motivo,
    )
    _db_movimientos[_next_mov_id] = mov
    _next_mov_id += 1
    _actualizar_stock(id_producto, id_bodega, cantidad, positivo=False)
    return mov


def realizar_traslado(id_producto: int, id_bodega_origen: int,
                      id_bodega_destino: int, id_usuario: int,
                      cantidad: int, motivo: str = "traslado entre bodegas") -> Tuple[Movimiento, Movimiento]:
    """
    Traslada stock de una bodega a otra.
    Genera dos movimientos: salida en origen y entrada en destino.
    """
    global _next_mov_id
    stock_origen = _db_stock.get((id_producto, id_bodega_origen))
    if not stock_origen or stock_origen.cantidad_disponible < cantidad:
        raise ValueError("Stock insuficiente en bodega origen para el traslado.")

    mov_salida = Movimiento(
        id_movimiento=_next_mov_id,
        id_producto=id_producto, id_bodega=id_bodega_origen,
        id_usuario=id_usuario, tipo=TipoMovimiento.TRASLADO_SALIDA,
        cantidad=cantidad, motivo=motivo,
    )
    _db_movimientos[_next_mov_id] = mov_salida
    _next_mov_id += 1
    _actualizar_stock(id_producto, id_bodega_origen, cantidad, positivo=False)

    mov_entrada = Movimiento(
        id_movimiento=_next_mov_id,
        id_producto=id_producto, id_bodega=id_bodega_destino,
        id_usuario=id_usuario, tipo=TipoMovimiento.TRASLADO_ENTRADA,
        cantidad=cantidad, motivo=motivo,
    )
    _db_movimientos[_next_mov_id] = mov_entrada
    _next_mov_id += 1
    _actualizar_stock(id_producto, id_bodega_destino, cantidad, positivo=True)

    return mov_salida, mov_entrada


def ajustar_stock(id_producto: int, id_bodega: int, id_usuario: int,
                  cantidad_nueva: int, motivo: str) -> Movimiento:
    """
    Ajusta el stock a una cantidad especifica tras un conteo fisico.
    Genera un movimiento de ajuste positivo o negativo segun corresponda.
    """
    global _next_mov_id
    stock = _db_stock.get((id_producto, id_bodega))
    actual = stock.cantidad_disponible if stock else 0
    diferencia = cantidad_nueva - actual

    if diferencia == 0:
        raise ValueError("El stock ya es igual a la cantidad indicada. No se requiere ajuste.")

    tipo = TipoMovimiento.AJUSTE_POSITIVO if diferencia > 0 else TipoMovimiento.AJUSTE_NEGATIVO
    mov = Movimiento(
        id_movimiento=_next_mov_id,
        id_producto=id_producto, id_bodega=id_bodega,
        id_usuario=id_usuario, tipo=tipo,
        cantidad=abs(diferencia), motivo=motivo,
    )
    _db_movimientos[_next_mov_id] = mov
    _next_mov_id += 1
    _actualizar_stock(id_producto, id_bodega, abs(diferencia), positivo=(diferencia > 0))
    return mov


def obtener_stock_total(id_producto: int) -> int:
    """Retorna el stock disponible total del producto en todas las bodegas."""
    return sum(
        s.cantidad_disponible
        for (pid, _), s in _db_stock.items()
        if pid == id_producto
    )


def obtener_historial(id_producto: int = None, id_bodega: int = None,
                      tipo: TipoMovimiento = None) -> List[Movimiento]:
    """Retorna el historial de movimientos filtrado por producto, bodega y/o tipo."""
    result = list(_db_movimientos.values())
    if id_producto:
        result = [m for m in result if m.id_producto == id_producto]
    if id_bodega:
        result = [m for m in result if m.id_bodega == id_bodega]
    if tipo:
        result = [m for m in result if m.tipo == tipo]
    return sorted(result, key=lambda m: m.fecha_movimiento, reverse=True)


def _actualizar_stock(id_producto: int, id_bodega: int,
                      cantidad: int, positivo: bool) -> None:
    global _next_stock_id
    key = (id_producto, id_bodega)
    if key not in _db_stock:
        _db_stock[key] = StockBodega(_next_stock_id, id_producto, id_bodega)
        _next_stock_id += 1
    if positivo:
        _db_stock[key].incrementar(cantidad)
    else:
        _db_stock[key].decrementar(cantidad)
