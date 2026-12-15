# modelos de pedido y detalle de compra

from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from app_catalogo.models import Producto


class Pedido(models.Model):
    OPCIONES_ESTADO = [
        ("PENDIENTE", "Pendiente"),
        ("PAGADO", "Pagado"),
        ("ENVIADO", "Enviado"),
        ("ENTREGADO", "Entregado"),
        ("CANCELADO", "Cancelado"),
    ]
    OPCIONES_PAGO = [
        ("CONTRAENTREGA", "Pago contra entrega"),
        ("TRANSFERENCIA", "Transferencia bancaria"),
    ]

    cliente = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="pedidos",
    )
    creado_en = models.DateTimeField(auto_now_add=True)
    estado = models.CharField(max_length=10, choices=OPCIONES_ESTADO, default="PENDIENTE")
    metodo_pago = models.CharField(max_length=15, choices=OPCIONES_PAGO, default="CONTRAENTREGA")
    direccion_entrega = models.CharField(max_length=200)
    notas = models.CharField(max_length=200, blank=True)
    total = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    class Meta:
        ordering = ["-creado_en"]

    def clean(self):
        super().clean()
        direccion_limpia = " ".join((self.direccion_entrega or "").split())
        if not direccion_limpia:
            raise ValidationError({"direccion_entrega": "La direccion de entrega no puede estar vacia."})

        if self.total is not None and self.total < Decimal("0"):
            raise ValidationError({"total": "El total del pedido no puede ser negativo."})

        self.direccion_entrega = direccion_limpia
        self.notas = " ".join((self.notas or "").split())

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Pedido #{self.id} - {self.cliente.username}"


class DetallePedido(models.Model):
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name="detalles")
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT)
    nombre_producto = models.CharField(max_length=120)
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    cantidad = models.PositiveIntegerField()

    def clean(self):
        super().clean()
        if self.precio_unitario is not None and self.precio_unitario < Decimal("0"):
            raise ValidationError({"precio_unitario": "El precio unitario no puede ser negativo."})
        if self.cantidad is not None and self.cantidad < 1:
            raise ValidationError({"cantidad": "La cantidad debe ser al menos 1."})

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def subtotal(self):
        return self.precio_unitario * self.cantidad

    def __str__(self):
        return f"{self.cantidad} x {self.nombre_producto}"