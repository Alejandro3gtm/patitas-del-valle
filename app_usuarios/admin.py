# configuracion del administrador para perfiles y mascotas

from django.contrib import admin
from .models import Mascota, Perfil


@admin.register(Perfil)
class PerfilAdmin(admin.ModelAdmin):
    list_display = ("usuario", "telefono", "barrio", "direccion")
    search_fields = ("usuario__username", "usuario__first_name", "telefono", "barrio")


@admin.register(Mascota)
class MascotaAdmin(admin.ModelAdmin):
    list_display = ("nombre", "especie", "raza", "edad_anios", "propietario")
    list_filter = ("especie",)
    search_fields = ("nombre", "propietario__username")