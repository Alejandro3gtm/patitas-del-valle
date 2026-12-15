# modelo de agendamiento de citas

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from app_catalogo.models import Servicio
from app_usuarios.models import Mascota


class Cita(models.Model):
    OPCIONES_ESTADO = [
        ("SOLICITADA", "Solicitada"),
        ("CONFIRMADA", "Confirmada"),
        ("REALIZADA", "Realizada"),
        ("CANCELADA", "Cancelada"),
    ]

    cliente = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="citas",
    )
    mascota = models.ForeignKey(Mascota, on_delete=models.CASCADE, related_name="citas")
    servicio = models.ForeignKey(Servicio, on_delete=models.PROTECT, related_name="citas")
    fecha_hora = models.DateTimeField(verbose_name="Fecha y hora")
    estado = models.CharField(max_length=10, choices=OPCIONES_ESTADO, default="SOLICITADA")
    observaciones = models.CharField(max_length=200, blank=True)
    creada_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["fecha_hora"]

    def clean(self):
        super().clean()
        if self.fecha_hora is not None and self.fecha_hora < timezone.now():
            raise ValidationError({"fecha_hora": "La fecha y hora de la cita no pueden estar en el pasado."})

        self.observaciones = " ".join((self.observaciones or "").split())

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.servicio.nombre} - {self.mascota.nombre} ({self.fecha_hora:%d/%m/%Y %H:%M})"