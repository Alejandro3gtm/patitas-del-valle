from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase

from .models import Categoria, Producto


class ProductoValidacionTests(TestCase):
    def setUp(self):
        self.categoria = Categoria.objects.create(nombre="Prueba")

    def test_precio_negativo_no_pasa_la_validacion(self):
        producto = Producto(nombre="X", precio=Decimal("-5"), stock=1, categoria=self.categoria)
        with self.assertRaises(ValidationError):
            producto.full_clean()

    def test_la_base_de_datos_rechaza_precio_negativo(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Producto.objects.create(nombre="X", precio=Decimal("-5"), stock=1, categoria=self.categoria)