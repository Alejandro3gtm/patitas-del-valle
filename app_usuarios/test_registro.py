from django.contrib.auth.models import User
from django.core import mail, signing
from django.test import TestCase
from django.urls import reverse

from .views import SALT_ACTIVACION


def datos_validos(**cambios):
    datos = {
        "username": "cliente1", "first_name": "Ana", "last_name": "Perez",
        "email": "ana@example.com", "email2": "ana@example.com",
        "telefono": "3001234567", "barrio": "Granada", "direccion": "Calle 5 # 10-20",
        "password": "ClaveSegura2026*", "password2": "ClaveSegura2026*",
    }
    datos.update(cambios)
    return datos


class RegistroTests(TestCase):
    def registrar(self, **cambios):
        return self.client.post(reverse("registro"), datos_validos(**cambios))

    def test_direccion_solo_espacios_se_rechaza(self):
        self.registrar(direccion="     ")
        self.assertEqual(User.objects.count(), 0)

    def test_direccion_vacia_se_rechaza(self):
        self.registrar(direccion="")
        self.assertEqual(User.objects.count(), 0)

    def test_correos_distintos_se_rechazan(self):
        self.registrar(email2="otro@example.com")
        self.assertEqual(User.objects.count(), 0)

    def test_correo_invalido_se_rechaza(self):
        self.registrar(email="no-es-correo", email2="no-es-correo")
        self.assertEqual(User.objects.count(), 0)

    def test_registro_valido_crea_cuenta_inactiva_y_envia_correo(self):
        self.registrar()
        usuario = User.objects.get(username="cliente1")
        self.assertFalse(usuario.is_active)
        self.assertEqual(len(mail.outbox), 1)

    def test_no_se_puede_entrar_sin_activar(self):
        self.registrar()
        entro = self.client.login(username="cliente1", password="ClaveSegura2026*")
        self.assertFalse(entro)

    def test_enlace_activa_la_cuenta(self):
        self.registrar()
        usuario = User.objects.get(username="cliente1")
        token = signing.dumps({"uid": usuario.pk}, salt=SALT_ACTIVACION)
        self.client.get(reverse("activar_cuenta", args=[token]))
        usuario.refresh_from_db()
        self.assertTrue(usuario.is_active)

    def test_enlace_alterado_no_activa(self):
        self.registrar()
        self.client.get(reverse("activar_cuenta", args=["token-falso"]))
        self.assertFalse(User.objects.get(username="cliente1").is_active)