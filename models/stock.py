from datetime import datetime


class StockBodega:
    """
    Registro del stock actual de un producto especifico en una bodega especifica.
    Es la tabla central de consulta rapida de disponibilidad.
    """

    def __init__(self, id_stock: int, id_producto: int, id_bodega: int,
                 cantidad_disponible: int = 0, cantidad_reservada: int = 0):
        self.id_stock             = id_stock
        self.id_producto          = id_producto
        self.id_bodega            = id_bodega
        self.cantidad_disponible  = cantidad_disponible
        self.cantidad_reservada   = cantidad_reservada
        self.ultima_actualizacion = datetime.now()

    def cantidad_total(self) -> int:
        """Retorna el stock total incluyendo unidades reservadas."""
        return self.cantidad_disponible + self.cantidad_reservada

    def reservar(self, cantidad: int) -> None:
        """Reserva unidades para pedidos pendientes."""
        if cantidad > self.cantidad_disponible:
            raise ValueError(
                f"No hay suficiente stock disponible. "
                f"Disponible: {self.cantidad_disponible}, Solicitado: {cantidad}"
            )
        self.cantidad_disponible -= cantidad
        self.cantidad_reservada  += cantidad
        self.ultima_actualizacion = datetime.now()

    def liberar_reserva(self, cantidad: int) -> None:
        """Libera unidades previamente reservadas (ej: pedido cancelado)."""
        liberado = min(cantidad, self.cantidad_reservada)
        self.cantidad_reservada  -= liberado
        self.cantidad_disponible += liberado
        self.ultima_actualizacion = datetime.now()

    def incrementar(self, cantidad: int) -> None:
        """Incrementa el stock disponible (entrada o traslado de entrada)."""
        self.cantidad_disponible  += cantidad
        self.ultima_actualizacion  = datetime.now()

    def decrementar(self, cantidad: int) -> None:
        """Reduce el stock disponible (salida o traslado de salida)."""
        if cantidad > self.cantidad_disponible:
            raise ValueError(
                f"Stock insuficiente en bodega. "
                f"Disponible: {self.cantidad_disponible}, Requerido: {cantidad}"
            )
        self.cantidad_disponible  -= cantidad
        self.ultima_actualizacion  = datetime.now()

    def to_dict(self) -> dict:
        return {
            "id_stock":             self.id_stock,
            "id_producto":          self.id_producto,
            "id_bodega":            self.id_bodega,
            "cantidad_disponible":  self.cantidad_disponible,
            "cantidad_reservada":   self.cantidad_reservada,
            "cantidad_total":       self.cantidad_total(),
            "ultima_actualizacion": str(self.ultima_actualizacion),
        }

    def __repr__(self):
        return (f"<StockBodega prod={self.id_producto} bod={self.id_bodega} "
                f"disp={self.cantidad_disponible} res={self.cantidad_reservada}>")
