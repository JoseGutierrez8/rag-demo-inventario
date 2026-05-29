from enum import Enum
from datetime import datetime


class Categoria:
    """Clasificacion jerarquica de productos del inventario."""

    def __init__(self, id_categoria: int, nombre: str,
                 descripcion: str = None, id_categoria_padre: int = None,
                 activo: bool = True):
        self.id_categoria        = id_categoria
        self.nombre              = nombre
        self.descripcion         = descripcion
        self.id_categoria_padre  = id_categoria_padre
        self.activo              = activo

    def to_dict(self) -> dict:
        return {
            "id_categoria":       self.id_categoria,
            "nombre":             self.nombre,
            "descripcion":        self.descripcion,
            "id_categoria_padre": self.id_categoria_padre,
            "activo":             self.activo,
        }

    def __repr__(self):
        return f"<Categoria id={self.id_categoria} nombre={self.nombre!r}>"


class Producto:
    """
    Entidad central del sistema de inventario.
    Representa un articulo fisico con sus precios, unidad de medida y limites de stock.
    """

    UNIDADES_VALIDAS = ["unidad", "caja", "kg", "litro", "metro", "par", "rollo", "paquete"]

    def __init__(self, id_producto: int, nombre: str, id_categoria: int,
                 precio_compra: float, precio_venta: float,
                 stock_minimo: int = 5, stock_maximo: int = 1000,
                 unidad_medida: str = "unidad", codigo_barras: str = None,
                 descripcion: str = None, peso_kg: float = None,
                 activo: bool = True):
        self.id_producto   = id_producto
        self.nombre        = nombre
        self.id_categoria  = id_categoria
        self.precio_compra = precio_compra
        self.precio_venta  = precio_venta
        self.stock_minimo  = stock_minimo
        self.stock_maximo  = stock_maximo
        self.unidad_medida = unidad_medida
        self.codigo_barras = codigo_barras
        self.descripcion   = descripcion
        self.peso_kg       = peso_kg
        self.activo        = activo

    def calcular_margen(self) -> float:
        """Retorna el margen de ganancia como porcentaje sobre el precio de compra."""
        if self.precio_compra == 0:
            return 0.0
        return round((self.precio_venta - self.precio_compra) / self.precio_compra * 100, 2)

    def esta_bajo_minimo(self, stock_actual: int) -> bool:
        """Indica si el stock actual esta por debajo del minimo configurado."""
        return stock_actual <= self.stock_minimo

    def esta_sobre_maximo(self, stock_actual: int) -> bool:
        """Indica si el stock actual supera el maximo permitido."""
        return stock_actual >= self.stock_maximo

    def validar_precio(self) -> bool:
        """Verifica que el precio de venta sea mayor al precio de compra."""
        return self.precio_venta > self.precio_compra

    def to_dict(self) -> dict:
        return {
            "id_producto":   self.id_producto,
            "nombre":        self.nombre,
            "id_categoria":  self.id_categoria,
            "codigo_barras": self.codigo_barras,
            "precio_compra": self.precio_compra,
            "precio_venta":  self.precio_venta,
            "stock_minimo":  self.stock_minimo,
            "stock_maximo":  self.stock_maximo,
            "unidad_medida": self.unidad_medida,
            "descripcion":   self.descripcion,
            "peso_kg":       self.peso_kg,
            "margen_%":      self.calcular_margen(),
            "activo":        self.activo,
        }

    def __repr__(self):
        return (f"<Producto id={self.id_producto} nombre={self.nombre!r} "
                f"compra={self.precio_compra} venta={self.precio_venta}>")
