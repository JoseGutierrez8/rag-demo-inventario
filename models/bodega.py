class Bodega:
    """
    Almacen fisico donde se guarda el inventario.
    Cada bodega tiene un responsable y una capacidad maxima en unidades.
    """

    def __init__(self, id_bodega: int, nombre: str, ubicacion: str,
                 ciudad: str, responsable: str, telefono: str = None,
                 capacidad_maxima: int = None, activo: bool = True):
        self.id_bodega        = id_bodega
        self.nombre           = nombre
        self.ubicacion        = ubicacion
        self.ciudad           = ciudad
        self.responsable      = responsable
        self.telefono         = telefono
        self.capacidad_maxima = capacidad_maxima
        self.activo           = activo

    def tiene_capacidad(self, stock_actual: int, cantidad_nueva: int) -> bool:
        """Verifica si la bodega tiene capacidad para recibir cantidad_nueva unidades mas."""
        if self.capacidad_maxima is None:
            return True
        return (stock_actual + cantidad_nueva) <= self.capacidad_maxima

    def to_dict(self) -> dict:
        return {
            "id_bodega":        self.id_bodega,
            "nombre":           self.nombre,
            "ubicacion":        self.ubicacion,
            "ciudad":           self.ciudad,
            "responsable":      self.responsable,
            "telefono":         self.telefono,
            "capacidad_maxima": self.capacidad_maxima,
            "activo":           self.activo,
        }

    def __repr__(self):
        return f"<Bodega id={self.id_bodega} nombre={self.nombre!r} ciudad={self.ciudad!r}>"
