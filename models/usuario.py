from enum import Enum


class RolUsuario(str, Enum):
    ADMINISTRADOR = "administrador"
    BODEGUERO     = "bodeguero"
    COMPRAS       = "compras"
    AUDITOR       = "auditor"
    VISUALIZADOR  = "visualizador"

    def puede_registrar_movimientos(self) -> bool:
        return self in (RolUsuario.ADMINISTRADOR, RolUsuario.BODEGUERO)

    def puede_crear_pedidos(self) -> bool:
        return self in (RolUsuario.ADMINISTRADOR, RolUsuario.COMPRAS)

    def puede_ver_reportes(self) -> bool:
        return self in (RolUsuario.ADMINISTRADOR, RolUsuario.AUDITOR,
                        RolUsuario.COMPRAS)

    def puede_gestionar_usuarios(self) -> bool:
        return self == RolUsuario.ADMINISTRADOR


class Usuario:
    """
    Persona con acceso al sistema de inventario.
    Cada usuario tiene un rol que determina sus permisos.
    """

    def __init__(self, id_usuario: int, nombre: str, email: str,
                 password_hash: str, rol: RolUsuario,
                 bodega_asignada: int = None, activo: bool = True):
        self.id_usuario      = id_usuario
        self.nombre          = nombre
        self.email           = email
        self.password_hash   = password_hash
        self.rol             = rol
        self.bodega_asignada = bodega_asignada
        self.ultimo_acceso   = None
        self.activo          = activo

    def tiene_acceso_bodega(self, id_bodega: int) -> bool:
        """Verifica si el usuario tiene acceso a una bodega especifica."""
        if self.bodega_asignada is None:
            return True
        return self.bodega_asignada == id_bodega

    def to_dict(self) -> dict:
        return {
            "id_usuario":      self.id_usuario,
            "nombre":          self.nombre,
            "email":           self.email,
            "rol":             self.rol.value,
            "bodega_asignada": self.bodega_asignada,
            "ultimo_acceso":   str(self.ultimo_acceso) if self.ultimo_acceso else None,
            "activo":          self.activo,
        }

    def __repr__(self):
        return f"<Usuario id={self.id_usuario} email={self.email!r} rol={self.rol.value}>"
