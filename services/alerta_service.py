from typing import List
from models.alerta   import Alerta, TipoAlerta, NivelAlerta
from models.producto import Producto

_db_alertas: dict[int, Alerta] = {}
_next_alerta_id = 1


def verificar_stock_minimo(producto: Producto, stock_actual: int,
                            id_bodega: int = None) -> Optional[Alerta]:
    """
    Verifica si el stock actual esta por debajo del minimo y genera alerta.
    Retorna la alerta generada o None si el stock es suficiente.
    """
    if stock_actual <= 0:
        return generar_alerta(
            id_producto=producto.id_producto,
            tipo=TipoAlerta.STOCK_AGOTADO,
            nivel=NivelAlerta.CRITICA,
            mensaje=(f"CRITICO: Producto '{producto.nombre}' sin stock. "
                     f"Stock actual: 0 unidades."),
            id_bodega=id_bodega,
            stock_actual=0,
        )
    elif producto.esta_bajo_minimo(stock_actual):
        deficit = producto.stock_minimo - stock_actual
        nivel = NivelAlerta.ALTA if deficit > producto.stock_minimo * 0.5 else NivelAlerta.MEDIA
        return generar_alerta(
            id_producto=producto.id_producto,
            tipo=TipoAlerta.STOCK_MINIMO,
            nivel=nivel,
            mensaje=(f"Stock bajo en '{producto.nombre}'. "
                     f"Actual: {stock_actual}, Minimo: {producto.stock_minimo}, "
                     f"Deficit: {deficit} unidades."),
            id_bodega=id_bodega,
            stock_actual=stock_actual,
        )
    return None


def generar_alerta(id_producto: int, tipo: TipoAlerta, nivel: NivelAlerta,
                   mensaje: str, id_bodega: int = None,
                   stock_actual: int = None) -> Alerta:
    """Crea y registra una nueva alerta en el sistema."""
    global _next_alerta_id
    alerta = Alerta(_next_alerta_id, id_producto, tipo, nivel, mensaje,
                    id_bodega, stock_actual)
    _db_alertas[_next_alerta_id] = alerta
    _next_alerta_id += 1
    return alerta


def resolver_alerta(id_alerta: int) -> Alerta:
    """Marca una alerta como resuelta."""
    alerta = _db_alertas.get(id_alerta)
    if not alerta:
        raise ValueError(f"Alerta {id_alerta} no encontrada.")
    alerta.resolver()
    return alerta


def obtener_alertas_activas(nivel: NivelAlerta = None) -> List[Alerta]:
    """Retorna alertas no resueltas, opcionalmente filtradas por nivel."""
    activas = [a for a in _db_alertas.values() if not a.resuelta]
    if nivel:
        activas = [a for a in activas if a.nivel == nivel]
    return sorted(activas, key=lambda a: a.fecha_generacion, reverse=True)


def obtener_alertas_criticas() -> List[Alerta]:
    """Retorna solo las alertas de nivel critico no resueltas."""
    return obtener_alertas_activas(NivelAlerta.CRITICA)
