from typing import List, Optional
from models.producto import Producto, Categoria

_db_productos: dict[int, Producto]  = {}
_db_categorias: dict[int, Categoria] = {}
_next_prod_id = 1
_next_cat_id  = 1


def crear_categoria(nombre: str, descripcion: str = None,
                    id_padre: int = None) -> Categoria:
    global _next_cat_id
    cat = Categoria(_next_cat_id, nombre, descripcion, id_padre)
    _db_categorias[_next_cat_id] = cat
    _next_cat_id += 1
    return cat


def crear_producto(nombre: str, id_categoria: int, precio_compra: float,
                   precio_venta: float, stock_minimo: int = 5,
                   stock_maximo: int = 1000, unidad_medida: str = "unidad",
                   codigo_barras: str = None, descripcion: str = None) -> Producto:
    """Crea un nuevo producto validando que el precio de venta sea mayor al de compra."""
    global _next_prod_id
    if precio_venta <= precio_compra:
        raise ValueError("El precio de venta debe ser mayor al precio de compra.")
    if id_categoria not in _db_categorias:
        raise ValueError(f"La categoria {id_categoria} no existe.")
    if codigo_barras and any(p.codigo_barras == codigo_barras
                              for p in _db_productos.values()):
        raise ValueError(f"El codigo de barras {codigo_barras!r} ya esta registrado.")

    prod = Producto(_next_prod_id, nombre, id_categoria,
                    precio_compra, precio_venta, stock_minimo,
                    stock_maximo, unidad_medida, codigo_barras, descripcion)
    _db_productos[_next_prod_id] = prod
    _next_prod_id += 1
    return prod


def actualizar_precio(id_producto: int, precio_compra: float = None,
                       precio_venta: float = None) -> Producto:
    """Actualiza uno o ambos precios de un producto."""
    prod = _db_productos.get(id_producto)
    if not prod:
        raise ValueError(f"Producto {id_producto} no encontrado.")
    if precio_compra is not None:
        prod.precio_compra = precio_compra
    if precio_venta is not None:
        prod.precio_venta = precio_venta
    if not prod.validar_precio():
        raise ValueError("El precio de venta no puede ser menor al precio de compra.")
    return prod


def buscar_por_categoria(id_categoria: int) -> List[Producto]:
    """Retorna todos los productos activos de una categoria."""
    return [p for p in _db_productos.values()
            if p.id_categoria == id_categoria and p.activo]


def obtener_productos_criticos(stocks: dict) -> List[dict]:
    """
    Retorna los productos cuyo stock total esta en o por debajo del minimo.
    Requiere un diccionario {id_producto: stock_actual}.
    """
    criticos = []
    for prod in _db_productos.values():
        if not prod.activo:
            continue
        stock_actual = stocks.get(prod.id_producto, 0)
        if prod.esta_bajo_minimo(stock_actual):
            criticos.append({
                "producto":      prod.to_dict(),
                "stock_actual":  stock_actual,
                "stock_minimo":  prod.stock_minimo,
                "deficit":       prod.stock_minimo - stock_actual,
            })
    return sorted(criticos, key=lambda x: x["deficit"], reverse=True)
