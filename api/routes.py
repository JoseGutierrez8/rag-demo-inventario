"""
Endpoints REST del Sistema de Gestion de Inventario.
Organizado por entidad, cada grupo delega al service correspondiente.
"""
from flask import Flask, jsonify, request
from services.inventario_service import (registrar_entrada, registrar_salida,
                                          realizar_traslado, ajustar_stock,
                                          obtener_stock_total, obtener_historial)
from services.producto_service   import (crear_producto, actualizar_precio,
                                          buscar_por_categoria)
from services.pedido_service     import (crear_pedido, confirmar_pedido,
                                          recibir_mercaderia, cancelar_pedido,
                                          obtener_pedidos_proveedor)
from services.alerta_service     import (obtener_alertas_activas,
                                          obtener_alertas_criticas, resolver_alerta)
from models.movimiento import TipoMovimiento
from models.alerta     import NivelAlerta

app = Flask(__name__)

# ── Productos ─────────────────────────────────────────────────
@app.route("/api/productos", methods=["POST"])
def crear_producto_endpoint():
    data = request.get_json()
    try:
        prod = crear_producto(
            nombre=data["nombre"],
            id_categoria=data["id_categoria"],
            precio_compra=float(data["precio_compra"]),
            precio_venta=float(data["precio_venta"]),
            stock_minimo=int(data.get("stock_minimo", 5)),
            stock_maximo=int(data.get("stock_maximo", 1000)),
            unidad_medida=data.get("unidad_medida", "unidad"),
            codigo_barras=data.get("codigo_barras"),
            descripcion=data.get("descripcion"),
        )
        return jsonify(prod.to_dict()), 201
    except (KeyError, ValueError) as e:
        return jsonify({"error": str(e)}), 400

@app.route("/api/productos/<int:id_producto>/precio", methods=["PATCH"])
def actualizar_precio_endpoint(id_producto: int):
    data = request.get_json()
    try:
        prod = actualizar_precio(
            id_producto,
            precio_compra=data.get("precio_compra"),
            precio_venta=data.get("precio_venta"),
        )
        return jsonify(prod.to_dict())
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

@app.route("/api/productos/categoria/<int:id_categoria>", methods=["GET"])
def productos_por_categoria(id_categoria: int):
    return jsonify([p.to_dict() for p in buscar_por_categoria(id_categoria)])

# ── Movimientos de Inventario ─────────────────────────────────
@app.route("/api/movimientos/entrada", methods=["POST"])
def entrada_inventario():
    data = request.get_json()
    try:
        mov = registrar_entrada(
            id_producto=data["id_producto"],
            id_bodega=data["id_bodega"],
            id_usuario=data["id_usuario"],
            cantidad=int(data["cantidad"]),
            precio_unitario=float(data["precio_unitario"]),
            id_proveedor=data.get("id_proveedor"),
            id_pedido=data.get("id_pedido"),
            motivo=data.get("motivo", "compra"),
        )
        return jsonify(mov.to_dict()), 201
    except (KeyError, ValueError) as e:
        return jsonify({"error": str(e)}), 400

@app.route("/api/movimientos/salida", methods=["POST"])
def salida_inventario():
    data = request.get_json()
    try:
        mov = registrar_salida(
            id_producto=data["id_producto"],
            id_bodega=data["id_bodega"],
            id_usuario=data["id_usuario"],
            cantidad=int(data["cantidad"]),
            motivo=data.get("motivo", "venta"),
        )
        return jsonify(mov.to_dict()), 201
    except (KeyError, ValueError) as e:
        return jsonify({"error": str(e)}), 400

@app.route("/api/movimientos/traslado", methods=["POST"])
def traslado_inventario():
    data = request.get_json()
    try:
        sal, ent = realizar_traslado(
            id_producto=data["id_producto"],
            id_bodega_origen=data["id_bodega_origen"],
            id_bodega_destino=data["id_bodega_destino"],
            id_usuario=data["id_usuario"],
            cantidad=int(data["cantidad"]),
            motivo=data.get("motivo", "traslado entre bodegas"),
        )
        return jsonify({"salida": sal.to_dict(), "entrada": ent.to_dict()}), 201
    except (KeyError, ValueError) as e:
        return jsonify({"error": str(e)}), 400

@app.route("/api/movimientos/ajuste", methods=["POST"])
def ajuste_inventario():
    data = request.get_json()
    try:
        mov = ajustar_stock(
            id_producto=data["id_producto"],
            id_bodega=data["id_bodega"],
            id_usuario=data["id_usuario"],
            cantidad_nueva=int(data["cantidad_nueva"]),
            motivo=data["motivo"],
        )
        return jsonify(mov.to_dict()), 201
    except (KeyError, ValueError) as e:
        return jsonify({"error": str(e)}), 400

@app.route("/api/movimientos/historial", methods=["GET"])
def historial_movimientos():
    id_producto = request.args.get("id_producto", type=int)
    id_bodega   = request.args.get("id_bodega",   type=int)
    tipo_str    = request.args.get("tipo")
    tipo        = TipoMovimiento(tipo_str) if tipo_str else None
    movs = obtener_historial(id_producto, id_bodega, tipo)
    return jsonify([m.to_dict() for m in movs])

# ── Stock ─────────────────────────────────────────────────────
@app.route("/api/stock/<int:id_producto>", methods=["GET"])
def stock_producto(id_producto: int):
    total = obtener_stock_total(id_producto)
    return jsonify({"id_producto": id_producto, "stock_total": total})

# ── Pedidos de Compra ─────────────────────────────────────────
@app.route("/api/pedidos", methods=["POST"])
def crear_pedido_endpoint():
    data = request.get_json()
    try:
        items = [(i["id_producto"], i["cantidad"], i["precio_unitario"])
                 for i in data["items"]]
        pedido = crear_pedido(
            id_proveedor=data["id_proveedor"],
            id_usuario=data["id_usuario"],
            id_bodega_destino=data["id_bodega_destino"],
            items=items,
            observaciones=data.get("observaciones"),
        )
        return jsonify(pedido.to_dict()), 201
    except (KeyError, ValueError) as e:
        return jsonify({"error": str(e)}), 400

@app.route("/api/pedidos/<int:id_pedido>/recibir", methods=["POST"])
def recibir_pedido(id_pedido: int):
    data = request.get_json()
    try:
        pedido = recibir_mercaderia(id_pedido, data["cantidades_recibidas"])
        return jsonify(pedido.to_dict())
    except (KeyError, ValueError) as e:
        return jsonify({"error": str(e)}), 400

@app.route("/api/pedidos/<int:id_pedido>/cancelar", methods=["PATCH"])
def cancelar_pedido_endpoint(id_pedido: int):
    try:
        return jsonify(cancelar_pedido(id_pedido).to_dict())
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

# ── Alertas ───────────────────────────────────────────────────
@app.route("/api/alertas/activas", methods=["GET"])
def alertas_activas():
    nivel_str = request.args.get("nivel")
    nivel = NivelAlerta(nivel_str) if nivel_str else None
    return jsonify([a.to_dict() for a in obtener_alertas_activas(nivel)])

@app.route("/api/alertas/criticas", methods=["GET"])
def alertas_criticas():
    return jsonify([a.to_dict() for a in obtener_alertas_criticas()])

@app.route("/api/alertas/<int:id_alerta>/resolver", methods=["PATCH"])
def resolver_alerta_endpoint(id_alerta: int):
    try:
        return jsonify(resolver_alerta(id_alerta).to_dict())
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

if __name__ == "__main__":
    import config
    app.run(debug=config.DEBUG, port=5000)
