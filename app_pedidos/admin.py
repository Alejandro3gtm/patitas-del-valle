# configuracion del administrador para pedidos

from django.contrib import admin
from .models import DetallePedido, Pedido


class DetallePedidoInline(admin.TabularInline):
    model = DetallePedido
    extra = 0
    readonly_fields = ("producto", "nombre_producto", "precio_unitario", "cantidad")


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ("id", "cliente", "creado_en", "estado", "metodo_pago", "total")
    list_filter = ("estado", "metodo_pago", "creado_en")
    search_fields = ("id", "cliente__username", "direccion_entrega")
    list_editable = ("estado",)
    inlines = [DetallePedidoInline]