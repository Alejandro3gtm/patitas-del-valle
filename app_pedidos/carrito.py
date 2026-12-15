# manejo del carrito de compras en la sesion del navegador

from decimal import Decimal
from app_catalogo.models import Producto

LLAVE_CARRITO = "carrito"


def obtener_carrito(request):
    return request.session.get(LLAVE_CARRITO, {})


def guardar_carrito(request, carrito):
    request.session[LLAVE_CARRITO] = carrito
    request.session.modified = True


def unidades_producto(request, producto_id):
    return obtener_carrito(request).get(str(producto_id), 0)


def sumar_producto(request, producto_id, cantidad):
    if not isinstance(cantidad, int) or cantidad < 1:
        raise ValueError("La cantidad a agregar debe ser un entero mayor o igual a 1")
    carrito = obtener_carrito(request)
    clave = str(producto_id)
    carrito[clave] = carrito.get(clave, 0) + cantidad
    guardar_carrito(request, carrito)


def actualizar_cantidad(request, producto_id, cantidad):
    if not isinstance(cantidad, int) or cantidad < 1:
        raise ValueError("La cantidad debe ser un entero mayor o igual a 1")
    carrito = obtener_carrito(request)
    clave = str(producto_id)
    carrito[clave] = cantidad
    guardar_carrito(request, carrito)


def eliminar_producto(request, producto_id):
    carrito = obtener_carrito(request)
    clave = str(producto_id)
    carrito.pop(clave, None)
    guardar_carrito(request, carrito)


def limpiar_carrito(request):
    guardar_carrito(request, {})


def total_unidades(request):
    return sum(obtener_carrito(request).values())


def construir_resumen(request):
    # consulta los productos reales en base de datos y calcula subtotales
    carrito = obtener_carrito(request)
    ids_productos = [int(k) for k in carrito]
    productos = Producto.objects.filter(id__in=ids_productos)

    lineas = []
    total_general = Decimal("0")
    for prod in productos:
        cant = carrito[str(prod.id)]
        if cant < 1:
            continue
        subtotal = prod.precio * cant
        lineas.append({"producto": prod, "cantidad": cant, "subtotal": subtotal})
        total_general += subtotal
    return lineas, total_general


def convertir_entero(dato):
    # devuelve None si viene vacio, con espacios, decimales o texto
    if dato is None:
        return None
    texto = str(dato).strip()
    if not texto:
        return None
    try:
        return int(texto)
    except ValueError:
        return None