from enum import Enum
from datetime import datetime


class TipoAlerta(str, Enum):
    STOCK_MINIMO    = "stock_minimo"
    STOCK_AGOTADO   = "stock_agotado"
    STOCK_MAXIMO    = "stock_maximo"
    PEDIDO_ATRASADO = "pedido_atrasado"


class NivelAlerta(str, Enum):
    BAJA    = "baja"
    MEDIA   = "media"
    ALTA    = "alta"
    CRITICA = "critica"


class Alerta:
    """
    Notificacion automatica generada por el sistema cuando se detecta
    una condicion anomala en el inventario.
    """

    def __init__(self, id_alerta: int, id_producto: int, tipo: TipoAlerta,
                 nivel: NivelAlerta, mensaje: str,
                 id_bodega: int = None, stock_actual: int = None):
        self.id_alerta        = id_alerta
        self.id_producto      = id_producto
        self.id_bodega        = id_bodega
        self.tipo             = tipo
        self.nivel            = nivel
        self.mensaje          = mensaje
        self.stock_actual     = stock_actual
        self.fecha_generacion = datetime.now()
        self.resuelta         = False
        self.fecha_resolucion = None

    def resolver(self) -> None:
        """Marca la alerta como resuelta."""
        self.resuelta         = True
        self.fecha_resolucion = datetime.now()

    def es_critica(self) -> bool:
        return self.nivel == NivelAlerta.CRITICA

    def to_dict(self) -> dict:
        return {
            "id_alerta":        self.id_alerta,
            "id_producto":      self.id_producto,
            "id_bodega":        self.id_bodega,
            "tipo":             self.tipo.value,
            "nivel":            self.nivel.value,
            "mensaje":          self.mensaje,
            "stock_actual":     self.stock_actual,
            "fecha_generacion": str(self.fecha_generacion),
            "resuelta":         self.resuelta,
            "fecha_resolucion": str(self.fecha_resolucion) if self.fecha_resolucion else None,
        }

    def __repr__(self):
        return (f"<Alerta id={self.id_alerta} tipo={self.tipo.value} "
                f"nivel={self.nivel.value} resuelta={self.resuelta}>")
