# manejo del carrito de compras y citas en la sesion del navegador

from decimal import Decimal
from app_catalogo.models import Producto

LLAVE_CARRITO = "carrito"
LLAVE_CITAS_CARRITO = "citas_carrito"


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
    request.session.pop(LLAVE_CITAS_CARRITO, None)
    request.session.modified = True


def obtener_citas_carrito(request):
    return request.session.get(LLAVE_CITAS_CARRITO, [])


def agregar_cita_al_carrito(request, cita):
    citas_sesion = obtener_citas_carrito(request)
    # evita duplicar la misma cita si recargan o reenvian
    if any(item.get("cita_id") == cita.id for item in citas_sesion):
        return
    citas_sesion.append({
        "cita_id": cita.id,
        "servicio_nombre": cita.servicio.nombre,
        "mascota_nombre": cita.mascota.nombre,
        "fecha_hora_texto": timezone_formato(cita.fecha_hora),
        "precio": str(cita.servicio.precio),
    })
    request.session[LLAVE_CITAS_CARRITO] = citas_sesion
    request.session.modified = True


def quitar_cita_del_carrito(request, cita_id):
    citas_sesion = [item for item in obtener_citas_carrito(request) if item.get("cita_id") != cita_id]
    request.session[LLAVE_CITAS_CARRITO] = citas_sesion
    request.session.modified = True


def timezone_formato(fecha_hora):
    return fecha_hora.strftime("%d/%m/%Y %H:%M")


def total_unidades(request):
    return sum(obtener_carrito(request).values()) + len(obtener_citas_carrito(request))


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

    citas_lineas = []
    for item in obtener_citas_carrito(request):
        precio_cita = Decimal(str(item.get("precio", "0")))
        citas_lineas.append({
            "cita_id": item.get("cita_id"),
            "servicio_nombre": item.get("servicio_nombre", "Servicio"),
            "mascota_nombre": item.get("mascota_nombre", ""),
            "fecha_hora_texto": item.get("fecha_hora_texto", ""),
            "precio": precio_cita,
        })
        total_general += precio_cita

    return lineas, citas_lineas, total_general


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