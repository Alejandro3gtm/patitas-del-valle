# variables globales del carrito para las plantillas

from .carrito import total_unidades


def datos_carrito(request):
    return {"carrito_cantidad": total_unidades(request)}