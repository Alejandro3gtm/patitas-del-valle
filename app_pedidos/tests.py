# pruebas del carrito de compras y confirmacion de pedidos

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from app_catalogo.models import Categoria, Producto
from .models import Pedido


class PedidosTests(TestCase):
    def setUp(self):
        self.usuario = User.objects.create_user(username="laura", password="ClaveSegura2026!")
        categoria = Categoria.objects.create(nombre="Higiene")
        self.producto = Producto.objects.create(
            nombre="Shampoo Suave",
            precio=30000,
            stock=5,
            categoria=categoria,
        )

    def test_no_permite_agregar_mas_del_stock_disponible(self):
        self.client.post(reverse("agregar_al_carrito", args=[self.producto.id]), {"cantidad": 10})
        self.assertEqual(self.client.session.get("carrito", {}), {})

    def test_confirmar_pedido_descuenta_stock_y_vacia_carrito(self):
        self.client.login(username="laura", password="ClaveSegura2026!")
        self.client.post(reverse("agregar_al_carrito", args=[self.producto.id]), {"cantidad": 2})

        respuesta = self.client.post(
            reverse("confirmar_pedido"),
            {
                "direccion_entrega": "Carrera 66 # 10-45",
                "metodo_pago": "CONTRAENTREGA",
                "notas": "Llamar al llegar",
            },
        )
        pedido = Pedido.objects.get(cliente=self.usuario)
        self.assertRedirects(respuesta, reverse("detalle_pedido", args=[pedido.id]))
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.stock, 3)
        self.assertEqual(self.client.session.get("carrito"), {})