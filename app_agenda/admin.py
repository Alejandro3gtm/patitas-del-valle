# configuracion del administrador para citas

from django.contrib import admin
from .models import Cita


@admin.register(Cita)
class CitaAdmin(admin.ModelAdmin):
    list_display = ("id", "fecha_hora", "servicio", "mascota", "cliente", "estado")
    list_filter = ("estado", "servicio", "fecha_hora")
    search_fields = ("cliente__username", "mascota__nombre")
    list_editable = ("estado",)