# vistas del carrito de compras

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from app_catalogo.models import Producto
from . import carrito


def ver_carrito(request):
    items, total = carrito.construir_resumen(request)
    return render(request, "app_pedidos/carrito.html", {"items": items, "total": total})


@require_POST
def agregar_al_carrito(request, id):
    producto = get_object_or_404(Producto, id=id, disponible=True)
    cantidad = max(1, carrito.convertir_entero(request.POST.get("cantidad"), 1))
    actual = carrito.unidades_producto(request, producto.id)

    if actual + cantidad > producto.stock:
        restante = max(0, producto.stock - actual)
        messages.error(
            request,
            f"Inventario insuficiente de {producto.nombre}. Solo puedes agregar {restante} unidad(es) mas",
        )
        return redirect("detalle_producto", id=producto.id)

    carrito.sumar_producto(request, producto.id, cantidad)
    messages.success(request, f"{producto.nombre} agregado al carrito")
    return redirect("ver_carrito")


@require_POST
def actualizar_carrito(request, id):
    producto = get_object_or_404(Producto, id=id)
    cantidad = carrito.convertir_entero(request.POST.get("cantidad"), 1)

    if cantidad > producto.stock:
        messages.error(request, f"Solo hay {producto.stock} unidad(es) disponibles de {producto.nombre}")
    else:
        carrito.actualizar_cantidad(request, producto.id, cantidad)
        messages.info(request, "Cantidad actualizada en el carrito")
    return redirect("ver_carrito")


@require_POST
def quitar_del_carrito(request, id):
    carrito.eliminar_producto(request, id)
    messages.info(request, "Producto eliminado del carrito")
    return redirect("ver_carrito")


@require_POST
def vaciar_carrito(request):
    carrito.limpiar_carrito(request)
    messages.info(request, "El carrito quedo vacio")
    return redirect("ver_carrito")