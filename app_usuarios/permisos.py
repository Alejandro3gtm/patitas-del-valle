# configuracion de grupos y permisos por rol

from functools import wraps

from django.contrib import messages
from django.contrib.auth.models import Group, Permission
from django.shortcuts import redirect

GRUPO_CLIENTE = "Cliente"
GRUPO_ADMIN = "Administrador"


def crear_roles():
    # crea los grupos base si no existen y asigna permisos al administrador
    cliente, _ = Group.objects.get_or_create(name=GRUPO_CLIENTE)
    admin_grupo, _ = Group.objects.get_or_create(name=GRUPO_ADMIN)

    permisos_negocio = Permission.objects.filter(
        content_type__app_label__in=["app_usuarios", "app_catalogo", "app_pedidos", "app_agenda"]
    )
    admin_grupo.permissions.set(permisos_negocio)
    return cliente, admin_grupo


def es_administrador(usuario):
    # verifica si el usuario es superusuario o pertenece al grupo administrador
    if not usuario.is_authenticated:
        return False
    return usuario.is_superuser or usuario.groups.filter(name=GRUPO_ADMIN).exists()


def solo_administradores(vista):
    # restringe el acceso a vistas exclusivas del administrador
    @wraps(vista)
    def interna(request, *args, **kwargs):
        if not es_administrador(request.user):
            messages.error(request, "No tienes permiso para acceder a esta seccion")
            return redirect("inicio")
        return vista(request, *args, **kwargs)

    return interna