# Sistema de Gestion de Inventario

Sistema de control de inventario multi-bodega con gestion de pedidos de compra,
trazabilidad de movimientos y alertas automaticas de stock.
Usado como dataset de prueba para el proyecto RAG de IA 2026 — UMG.

## Modelos principales
- **Producto** — Catalogo con precios de compra/venta, stock minimo/maximo
- **Bodega** — Almacenes fisicos con responsable y capacidad
- **Proveedor** — Empresas suministradoras con plazo de entrega
- **Usuario** — Roles: administrador, bodeguero, compras, auditor, visualizador
- **Movimiento** — Historial: entrada, salida, traslado, ajuste
- **StockBodega** — Stock actual por producto por bodega
- **PedidoCompra** — Ordenes a proveedores con estados: borrador->enviado->confirmado->recibido
- **DetallePedido** — Items de cada pedido
- **Alerta** — Notificaciones de stock minimo, agotado, maximo, pedido atrasado

## Servicios implementados
- **inventario_service** — registrar_entrada, registrar_salida, realizar_traslado, ajustar_stock
- **producto_service** — crear_producto, actualizar_precio, obtener_productos_criticos
- **pedido_service** — crear_pedido, confirmar_pedido, recibir_mercaderia, cancelar_pedido
- **alerta_service** — verificar_stock_minimo, generar_alerta, resolver_alerta
- **reporte_service** — reporte_stock_general, reporte_valorizado, reporte_movimientos

## Tablas de base de datos
- productos, categorias, bodegas, proveedores, usuarios
- movimientos, stock_bodega, pedidos_compra, detalle_pedido, alertas
