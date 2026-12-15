# modelos de perfil y mascota del cliente

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class Perfil(models.Model):
    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="perfil",
    )
    telefono = models.CharField(max_length=15, blank=True, verbose_name="Telefono")
    direccion = models.CharField(max_length=200, blank=True, verbose_name="Direccion")
    barrio = models.CharField(max_length=80, blank=True, verbose_name="Barrio")

    class Meta:
        verbose_name = "perfil"
        verbose_name_plural = "perfiles"

    def clean(self):
        super().clean()
        telefono_limpio = "".join((self.telefono or "").split())
        if telefono_limpio and not telefono_limpio.isdigit():
            raise ValidationError({"telefono": "El telefono solo debe llevar numeros."})

        self.telefono = telefono_limpio
        self.direccion = " ".join((self.direccion or "").split())
        self.barrio = " ".join((self.barrio or "").split())

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Perfil de {self.usuario.username}"


class Mascota(models.Model):
    OPCIONES_ESPECIE = [
        ("PERRO", "Perro"),
        ("GATO", "Gato"),
        ("OTRA", "Otra"),
    ]

    propietario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="mascotas",
    )
    nombre = models.CharField(max_length=60, verbose_name="Nombre")
    especie = models.CharField(max_length=5, choices=OPCIONES_ESPECIE, default="PERRO")
    raza = models.CharField(max_length=60, blank=True, verbose_name="Raza")
    edad_anios = models.PositiveSmallIntegerField(default=1, verbose_name="Edad en anios")

    class Meta:
        ordering = ["nombre"]

    def clean(self):
        super().clean()
        nombre_limpio = " ".join((self.nombre or "").split())
        raza_limpia = " ".join((self.raza or "").split())

        if not nombre_limpio:
            raise ValidationError({"nombre": "Debes escribir el nombre de la mascota."})

        if self.edad_anios is not None and (self.edad_anios < 0 or self.edad_anios > 40):
            raise ValidationError({"edad_anios": "La edad debe ser un numero entre 0 y 40."})

        self.nombre = nombre_limpio
        self.raza = raza_limpia

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.nombre} ({self.get_especie_display()})"