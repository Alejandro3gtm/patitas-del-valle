# Patitas del Valle - Tienda y agenda para mascotas

Aplicacion web hecha en Python y Django para tienda de productos y agenda de servicios de mascotas en Cali como peluqueria veterinaria y paseos Este proyecto lo hice en mi formacion de Analisis y Desarrollo de Software ADSO en el SENA CDTI

Sitio desplegado en Render https://patitas-alejandro-pulistar.onrender.com

## Que tiene el proyecto

- **Usuarios y mascotas:** registro de cuenta con activacion por correo login logout edicion de perfil y registro de mascotas del cliente
- **Tienda y servicios:** catalogo de productos filtro por categoria busqueda por nombre detalle de cada articulo y vista de servicios
- **Carrito y pedidos:** agregar productos y citas al carrito ajustar cantidades quitar citas validar inventario antes de confirmar el pedido y elegir metodo de pago
- **Agenda de citas:** agendar o cancelar citas por mascota servicio fecha y hora de lunes a sabado de 8 am a 5 pm controlando cruces de horario
- **Administracion:** gestion de productos categorias servicios pedidos y citas desde `/admin/`

## Como correrlo en local

1 Clonar o descargar el repo y entrar a la carpeta del proyecto
2 Crear y activar el entorno virtual
   ```bash
   python -m venv venv
   venv\Scripts\activate