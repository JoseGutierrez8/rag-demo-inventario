from typing import List, Dict
from models.movimiento import TipoMovimiento

def reporte_stock_general(db_stock: dict, db_productos: dict) -> List[dict]:
    """
    Genera reporte de stock actual de todos los productos en todas las bodegas.
    Incluye valor de inventario (stock x precio_compra).
    """
    reporte = []
    for (id_prod, id_bod), stock in db_stock.items():
        prod = db_productos.get(id_prod)
        if not prod or not prod.activo:
            continue
        valor = round(stock.cantidad_disponible * prod.precio_compra, 2)
        reporte.append({
            "id_producto":         id_prod,
            "nombre_producto":     prod.nombre,
            "id_bodega":           id_bod,
            "cantidad_disponible": stock.cantidad_disponible,
            "cantidad_reservada":  stock.cantidad_reservada,
            "precio_compra":       prod.precio_compra,
            "valor_inventario":    valor,
            "bajo_minimo":         prod.esta_bajo_minimo(stock.cantidad_disponible),
        })
    return sorted(reporte, key=lambda r: r["valor_inventario"], reverse=True)


def reporte_valorizado(db_stock: dict, db_productos: dict) -> dict:
    """
    Calcula el valor total del inventario por bodega y global.
    """
    por_bodega: Dict[int, float] = {}
    total_global = 0.0

    for (id_prod, id_bod), stock in db_stock.items():
        prod = db_productos.get(id_prod)
        if not prod or not prod.activo:
            continue
        valor = stock.cantidad_disponible * prod.precio_compra
        por_bodega[id_bod] = round(por_bodega.get(id_bod, 0) + valor, 2)
        total_global = round(total_global + valor, 2)

    return {
        "total_global_quetzales": total_global,
        "por_bodega": por_bodega,
        "num_productos_activos": sum(1 for p in db_productos.values() if p.activo),
    }


def reporte_movimientos_periodo(db_movimientos: dict,
                                 fecha_inicio=None, fecha_fin=None) -> dict:
    """Resumen de movimientos en un periodo: entradas, salidas y costo total."""
    movs = list(db_movimientos.values())
    if fecha_inicio:
        movs = [m for m in movs if m.fecha_movimiento >= fecha_inicio]
    if fecha_fin:
        movs = [m for m in movs if m.fecha_movimiento <= fecha_fin]

    entradas = [m for m in movs if m.tipo == TipoMovimiento.ENTRADA]
    salidas  = [m for m in movs if m.tipo == TipoMovimiento.SALIDA]

    return {
        "total_movimientos":   len(movs),
        "total_entradas":      sum(m.cantidad for m in entradas),
        "total_salidas":       sum(m.cantidad for m in salidas),
        "costo_total_entradas": round(sum(m.costo_total or 0 for m in entradas), 2),
        "num_traslados":       sum(1 for m in movs if "traslado" in m.tipo.value),
        "num_ajustes":         sum(1 for m in movs if "ajuste" in m.tipo.value),
    }
