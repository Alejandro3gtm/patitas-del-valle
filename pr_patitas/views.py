# vista inicial y manejadores de error del sitio

from django.shortcuts import render
from app_catalogo.models import Producto, Servicio


def inicio(request):
    contexto = {
        "destacados": Producto.objects.filter(disponible=True, stock__gt=0)[:4],
        "servicios": Servicio.objects.filter(activo=True)[:3],
    }
    return render(request, "inicio.html", contexto)


def pagina_no_encontrada(request, exception):
    return render(request, "404.html", status=404)


def error_servidor(request):
    return render(request, "500.html", status=500)