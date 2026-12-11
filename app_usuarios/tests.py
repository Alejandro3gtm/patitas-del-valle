# pruebas de registro inicio de sesion roles y mascotas

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Mascota, Perfil
from .permisos import GRUPO_CLIENTE, es_administrador


class UsuariosTests(TestCase):
    def test_registro_crea_usuario_perfil_y_rol_cliente(self):
        respuesta = self.client.post(
            reverse("registro"),
            {
                "username": "camila_cali",
                "first_name": "Camila",
                "last_name": "Gomez",
                "email": "camila@ejemplo.com",
                "telefono": "3105551234",
                "direccion": "Calle 5 # 38-20",
                "barrio": "San Fernando",
                "password": "ClaveSegura2026!",
                "password2": "ClaveSegura2026!",
            },
        )
        self.assertRedirects(respuesta, reverse("inicio"))
        usuario = User.objects.get(username="camila_cali")
        self.assertTrue(Perfil.objects.filter(usuario=usuario, barrio="San Fernando").exists())
        self.assertTrue(usuario.groups.filter(name=GRUPO_CLIENTE).exists())
        self.assertFalse(es_administrador(usuario))

    def test_crear_mascota_requiere_login_y_guarda_datos(self):
        usuario = User.objects.create_user(username="andres", password="ClaveSegura2026!")
        self.client.login(username="andres", password="ClaveSegura2026!")

        respuesta = self.client.post(
            reverse("nueva_mascota"),
            {"nombre": "Max", "especie": "PERRO", "raza": "Criollo", "edad_anios": "3"},
        )
        self.assertRedirects(respuesta, reverse("perfil"))
        self.assertTrue(Mascota.objects.filter(propietario=usuario, nombre="Max").exists())