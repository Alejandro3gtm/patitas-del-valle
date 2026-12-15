from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from app_catalogo.models import Categoria, Producto
from app_pedidos.models import Pedido


class PedidosYCarritoTests(TestCase):
    def setUp(self):
        self.usuario = User.objects.create_user(
            username="cliente_test",
            email="cliente@test.local",
            password="PasswordSegura123!",
        )
        self.categoria = Categoria.objects.create(nombre="Alimentos", descripcion="Comida para mascotas")
        self.producto = Producto.objects.create(
            nombre="Croquetas Premium",
            categoria=self.categoria,
            precio=45000,
            stock=10,
            disponible=True,
        )

    def test_rechaza_cantidad_cero_o_negativa_en_carrito(self):
        respuesta = self.client.post(
            reverse("agregar_al_carrito", args=[self.producto.id]),
            {"cantidad": "-3"},
        )
        self.assertEqual(respuesta.status_code, 302)
        self.assertEqual(self.client.session.get("carrito", {}), {})

        respuesta_cero = self.client.post(
            reverse("agregar_al_carrito", args=[self.producto.id]),
            {"cantidad": "0"},
        )
        self.assertEqual(respuesta_cero.status_code, 302)
        self.assertEqual(self.client.session.get("carrito", {}), {})

    def test_quitar_cita_del_carrito(self):
        self.client.force_login(self.usuario)
        sesion = self.client.session
        sesion["citas_carrito"] = [
            {
                "cita_id": 99,
                "servicio_nombre": "Bano y peluqueria",
                "mascota_nombre": "Max",
                "fecha_hora_texto": "2026-12-20 10:00",
                "precio": 35000,
            }
        ]
        sesion.save()

        respuesta = self.client.post(reverse("quitar_cita_carrito", args=[99]))
        self.assertEqual(respuesta.status_code, 302)
        self.assertEqual(self.client.session.get("citas_carrito", []), [])

    def test_confirmar_pedido_rechaza_direccion_sin_numeros(self):
        self.client.force_login(self.usuario)
        self.client.post(
            reverse("agregar_al_carrito", args=[self.producto.id]),
            {"cantidad": "1"},
        )
        respuesta = self.client.post(
            reverse("confirmar_pedido"),
            {
                "direccion_entrega": "mi casa",
                "metodo_pago": "CONTRAENTREGA",
                "notas": "",
            },
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(Pedido.objects.count(), 0)