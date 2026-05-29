class Proveedor:
    """
    Empresa o persona que suministra productos al inventario.
    Incluye datos de contacto y condiciones comerciales.
    """

    def __init__(self, id_proveedor: int, nombre_empresa: str,
                 telefono: str, email: str,
                 nombre_contacto: str = None, direccion: str = None,
                 pais: str = "Guatemala", nit: str = None,
                 plazo_entrega_dias: int = 7, activo: bool = True):
        self.id_proveedor       = id_proveedor
        self.nombre_empresa     = nombre_empresa
        self.nombre_contacto    = nombre_contacto
        self.telefono           = telefono
        self.email              = email
        self.direccion          = direccion
        self.pais               = pais
        self.nit                = nit
        self.plazo_entrega_dias = plazo_entrega_dias
        self.activo             = activo

    def to_dict(self) -> dict:
        return {
            "id_proveedor":       self.id_proveedor,
            "nombre_empresa":     self.nombre_empresa,
            "nombre_contacto":    self.nombre_contacto,
            "telefono":           self.telefono,
            "email":              self.email,
            "direccion":          self.direccion,
            "pais":               self.pais,
            "nit":                self.nit,
            "plazo_entrega_dias": self.plazo_entrega_dias,
            "activo":             self.activo,
        }

    def __repr__(self):
        return f"<Proveedor id={self.id_proveedor} empresa={self.nombre_empresa!r}>"
