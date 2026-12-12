# Patitas del Valle - Tienda y agenda para mascotas

Aplicacion web desarrollada en Python y Django para una tienda de productos y servicios para mascotas en Cali (peluqueria, veterinaria y paseos). Este proyecto hace parte de mi formacion en Analisis y Desarrollo de Software (ADSO) en el SENA CDTI.

## Que se puede hacer en la pagina

- **Usuarios y mascotas:** crear cuenta, iniciar y cerrar sesion, editar datos del perfil y registrar las mascotas de cada cliente.
- **Tienda y servicios:** ver el catalogo de productos, filtrar por categoria, buscar por nombre y revisar el detalle y disponibilidad de cada articulo.
- **Carrito y pedidos:** agregar productos al carrito, cambiar cantidades, validar que alcance el inventario antes de confirmar la compra y elegir pago contra entrega o transferencia bancaria.
- **Agenda de citas:** pedir o cancelar citas para las mascotas segun el servicio, la fecha y el horario de atencion (lunes a sabado de 8:00 a.m. a 5:00 p.m.), evitando que se crucen dos citas a la misma hora.
- **Panel de administracion:** gestionar productos, categorias, servicios, pedidos y citas desde `/admin/`, con alertas cuando un producto tiene poco inventario o esta agotado.

## Como instalar y correr el proyecto

1. Clonar o descargar el repositorio y entrar a la carpeta del proyecto.
2. Crear y activar el entorno virtual:
   ```bash
   python -m venv venv
   venv\Scripts\activate
Instalar las dependencias:

Bash
pip install -r requirements.txt
Crear las tablas en la base de datos y un usuario administrador:

Bash
python manage.py migrate
python manage.py createsuperuser
Encender el servidor local:

Bash
python manage.py runserver
Abrir en el navegador http://127.0.0.1:8000/.

Cargar datos de prueba
Si la base de datos esta vacia, inicia sesion con el usuario administrador, abre el menu Gestion en la barra superior y dale clic en Cargar datos (o entra directo a /catalogo/inicializar/) para crear las categorias, productos y servicios iniciales.

Ejecutar las pruebas
Para comprobar que todas las validaciones, el carrito, los pedidos y las citas funcionan bien:

Bash
python manage.py test
Autor
Alejandro Pulistar

Aprendiz SENA - Tecnologo en Analisis y Desarrollo de Software (CDTI Cali)