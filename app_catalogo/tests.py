# pruebas del catalogo de productos servicios y permisos

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Categoria, Producto


class CatalogoTests(TestCase):
    def setUp(self):
        self.cat_alimento = Categoria.objects.create(nombre="Alimento")
        self.cat_juguetes = Categoria.objects.create(nombre="Juguetes")
        Producto.objects.create(
            nombre="Croquetas Premium",
            precio=90000,
            stock=10,
            categoria=self.cat_alimento,
        )
        Producto.objects.create(
            nombre="Pelota Azul",
            precio=15000,
            stock=5,
            categoria=self.cat_juguetes,
        )

    def test_filtro_por_categoria_en_catalogo(self):
        respuesta = self.client.get(reverse("lista_productos"), {"categoria": self.cat_alimento.id})
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Croquetas Premium")
        self.assertNotContains(respuesta, "Pelota Azul")

    def test_cliente_normal_no_puede_ejecutar_inicializar(self):
        User.objects.create_user(username="cliente1", password="ClaveSegura2026!")
        self.client.login(username="cliente1", password="ClaveSegura2026!")

        respuesta = self.client.get(reverse("inicializar"))
        self.assertRedirects(respuesta, reverse("inicio"))