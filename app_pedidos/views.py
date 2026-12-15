# vistas del carrito y procesamiento de pedidos

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import F
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from app_catalogo.models import Producto
from app_usuarios.models import Perfil
from . import carrito
from .models import DetallePedido, Pedido


def ver_carrito(request):
    items, citas_items, total = carrito.construir_resumen(request)
    return render(
        request,
        "app_pedidos/carrito.html",
        {
            "items": items,
            "citas_items": citas_items,
            "total": total,
        },
    )


@login_required
@require_POST
def quitar_cita_carrito(request, cita_id):
    carrito.quitar_cita_del_carrito(request, cita_id)
    messages.info(request, "La cita se quito del carrito.")
    return redirect("ver_carrito")


@require_POST
def agregar_al_carrito(request, id):
    producto = get_object_or_404(Producto, id=id, disponible=True)
    cantidad = carrito.convertir_entero(request.POST.get("cantidad"))

    if cantidad is None or cantidad < 1:
        messages.error(request, "La cantidad debe ser un numero entero mayor o igual a 1.")
        return redirect("detalle_producto", id=producto.id)

    actual = carrito.unidades_producto(request, producto.id)

    if actual + cantidad > producto.stock:
        restante = max(0, producto.stock - actual)
        messages.error(
            request,
            f"Inventario insuficiente de {producto.nombre}. Solo puedes agregar {restante} unidad(es) mas.",
        )
        return redirect("detalle_producto", id=producto.id)

    carrito.sumar_producto(request, producto.id, cantidad)
    messages.success(request, f"{producto.nombre} agregado al carrito")
    return redirect("ver_carrito")


@require_POST
def actualizar_carrito(request, id):
    producto = get_object_or_404(Producto, id=id)
    cantidad = carrito.convertir_entero(request.POST.get("cantidad"))

    if cantidad is None or cantidad < 1:
        messages.error(
            request,
            "La cantidad debe ser un numero entero mayor o igual a 1. Para sacar el producto usa Eliminar.",
        )
    elif cantidad > producto.stock:
        messages.error(request, f"Solo hay {producto.stock} unidad(es) disponibles de {producto.nombre}.")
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


@login_required
def confirmar_pedido(request):
    items, citas_items, total = carrito.construir_resumen(request)
    if not items and not citas_items:
        messages.warning(request, "Tu carrito esta vacio")
        return redirect("lista_productos")
    if not items and citas_items:
        messages.info(
            request,
            "Solo tienes citas agendadas en el carrito. Revisa tus citas en la agenda o agrega productos para confirmar un pedido.",
        )
        return redirect("ver_carrito")

    perfil_usuario, _ = Perfil.objects.get_or_create(usuario=request.user)
    direccion = perfil_usuario.direccion
    metodo_pago = "CONTRAENTREGA"
    notas = ""
    errores = []

    if request.method == "POST":
        direccion = " ".join(request.POST.get("direccion_entrega", "").split())
        metodo_pago = request.POST.get("metodo_pago", "CONTRAENTREGA")
        notas = " ".join(request.POST.get("notas", "").split())

        if not direccion:
            errores.append("Debes ingresar una direccion de entrega")
        elif len(direccion) < 5 or len(direccion) > 200:
            errores.append("La direccion debe tener entre 5 y 200 caracteres")
        elif not (any(c.isalpha() for c in direccion) and any(c.isdigit() for c in direccion)):
            errores.append("Ingresa una direccion valida con letras y numeros (ej. Calle 5 # 10-20)")

        if metodo_pago not in dict(Pedido.OPCIONES_PAGO):
            errores.append("Selecciona un metodo de pago valido")

        if not errores:
            try:
                with transaction.atomic():
                    carro_actual = carrito.obtener_carrito(request)
                    ids = [int(k) for k in carro_actual]
                    productos_bloqueados = list(Producto.objects.select_for_update().filter(id__in=ids))

                    # Nunca crear un pedido vacio ni con cantidades menores a 1
                    if not productos_bloqueados or any(
                        carro_actual[str(p.id)] < 1 for p in productos_bloqueados
                    ):
                        messages.warning(request, "Tu carrito esta vacio o tiene cantidades invalidas")
                        return redirect("ver_carrito")

                    # El total se calcula de nuevo con los datos reales de este momento
                    total_real = sum(p.precio * carro_actual[str(p.id)] for p in productos_bloqueados)

                    faltantes = [
                        p.nombre for p in productos_bloqueados if carro_actual[str(p.id)] > p.stock
                    ]
                    if faltantes:
                        errores.append("Ya no hay inventario suficiente para: " + ", ".join(faltantes))
                    else:
                        nuevo_pedido = Pedido.objects.create(
                            cliente=request.user,
                            direccion_entrega=direccion,
                            metodo_pago=metodo_pago,
                            notas=notas,
                            total=total_real,
                        )
                        for prod in productos_bloqueados:
                            cant = carro_actual[str(prod.id)]
                            DetallePedido.objects.create(
                                pedido=nuevo_pedido,
                                producto=prod,
                                nombre_producto=prod.nombre,
                                precio_unitario=prod.precio,
                                cantidad=cant,
                            )
                            Producto.objects.filter(id=prod.id).update(stock=F("stock") - cant)

                        carrito.limpiar_carrito(request)
                        messages.success(request, f"Pedido #{nuevo_pedido.id} registrado correctamente")
                        return redirect("detalle_pedido", id=nuevo_pedido.id)
            except ValidationError as err:
                for lista_msgs in err.message_dict.values():
                    errores.extend(lista_msgs)

    contexto = {
        "items": items,
        "citas_items": citas_items,
        "total": total,
        "direccion": direccion,
        "metodo_pago": metodo_pago,
        "notas": notas,
        "errores": errores,
        "metodos": Pedido.OPCIONES_PAGO,
    }
    return render(request, "app_pedidos/confirmar.html", contexto)


@login_required
def mis_pedidos(request):
    pedidos = Pedido.objects.filter(cliente=request.user)
    return render(request, "app_pedidos/mis_pedidos.html", {"pedidos": pedidos})


@login_required
def detalle_pedido(request, id):
    pedido = get_object_or_404(Pedido, id=id, cliente=request.user)
    return render(request, "app_pedidos/pedido_detalle.html", {"pedido": pedido})