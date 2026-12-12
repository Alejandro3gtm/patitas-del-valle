# Patitas del Valle – Tienda y agenda para mascotas (Cali)

Proyecto integrador del curso de Desarrollo web con Python y Django (SENA – Tecnólogo en Análisis y Desarrollo de Software).

## Funcionalidades principales
- **Clientes:** registro, inicio y cierre de sesión con control de caché, gestión de perfil y registro de mascotas.
- **Catálogo:** listado de productos con filtros por categoría, búsqueda por nombre y vista de detalle.
- **Carrito y pedidos:** carrito basado en sesión, validación de inventario en tiempo real con bloqueo de filas (`select_for_update`), pago contra entrega o transferencia bancaria e historial de pedidos.
- **Agenda de servicios:** reserva y cancelación de citas para peluquería, veterinaria y paseos con validación de horarios y cupos.
- **Administración:** panel personalizado con alertas de inventario bajo, edición rápida desde lista y detalle de pedidos en solo lectura.
