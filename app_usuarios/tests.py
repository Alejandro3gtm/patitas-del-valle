# pruebas automaticas de registro sesion mascotas y roles

from django.contrib.auth.models import Group, User
from django.core import mail, signing
from django.test import TestCase
from django.urls import reverse

from .models import Mascota, Perfil
from .permisos import GRUPO_ADMIN, GRUPO_CLIENTE, crear_roles, es_administrador
from .views import SALT_ACTIVACION

DATOS_VALIDOS = {
    "first_name": "Laura",
    "last_name": "Gomez",
    "username": "laura",
    "email": "laura.gomez@gmail.com",
    "email2": "laura.gomez@gmail.com",
    "telefono": "3124567890",
    "barrio": "San Fernando",
    "direccion": "Calle 5 # 38-20",
    "password": "ClaveSegura#2026",
    "password2": "ClaveSegura#2026",
}


class RegistroTests(TestCase):
    def test_registro_valido_crea_usuario_inactivo_perfil_rol_y_envia_correo(self):
        respuesta = self.client.post(reverse("registro"), DATOS_VALIDOS)

        self.assertEqual(respuesta.status_code, 200)
        usuario = User.objects.get(username="laura")
        self.assertFalse(usuario.is_active)
        self.assertTrue(Perfil.objects.filter(usuario=usuario, barrio="San Fernando").exists())
        self.assertTrue(usuario.groups.filter(name=GRUPO_CLIENTE).exists())
        self.assertEqual(len(mail.outbox), 1)
        # sin activar la cuenta no se puede entrar a paginas protegidas
        self.assertEqual(self.client.get(reverse("perfil")).status_code, 302)

    def test_enlace_de_activacion_activa_la_cuenta(self):
        self.client.post(reverse("registro"), DATOS_VALIDOS)
        usuario = User.objects.get(username="laura")
        token = signing.dumps({"uid": usuario.pk}, salt=SALT_ACTIVACION)

        self.client.get(reverse("activar_cuenta", args=[token]))

        usuario.refresh_from_db()
        self.assertTrue(usuario.is_active)

    def test_correos_distintos_no_crean_usuario(self):
        datos = {**DATOS_VALIDOS, "email2": "otro@gmail.com"}
        respuesta = self.client.post(reverse("registro"), datos)

        self.assertContains(respuesta, "Los correos electronicos no coinciden")
        self.assertFalse(User.objects.filter(username="laura").exists())

    def test_direccion_solo_espacios_es_rechazada(self):
        respuesta = self.client.post(reverse("registro"), {**DATOS_VALIDOS, "direccion": "      "})

        self.assertContains(respuesta, "La direccion de entrega es obligatoria")
        self.assertFalse(User.objects.filter(username="laura").exists())

    def test_contrasenas_distintas_no_crean_usuario(self):
        datos = {**DATOS_VALIDOS, "password2": "otra-clave"}
        respuesta = self.client.post(reverse("registro"), datos)

        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Las contrasenas no coinciden")
        self.assertFalse(User.objects.filter(username="laura").exists())

    def test_usuario_duplicado_es_rechazado(self):
        User.objects.create_user("laura", "otro.correo@gmail.com", "ClaveSegura#2026")
        respuesta = self.client.post(reverse("registro"), DATOS_VALIDOS)

        self.assertContains(respuesta, "Ese nombre de usuario ya existe")
        self.assertEqual(User.objects.filter(username="laura").count(), 1)

    def test_correo_invalido_es_rechazado(self):
        datos = {**DATOS_VALIDOS, "email": "sin-arroba", "email2": "sin-arroba"}
        respuesta = self.client.post(reverse("registro"), datos)
        self.assertContains(respuesta, "Debes ingresar un correo electronico valido")

    def test_telefono_con_letras_es_rechazado(self):
        respuesta = self.client.post(reverse("registro"), {**DATOS_VALIDOS, "telefono": "300abc"})
        self.assertContains(respuesta, "El telefono solo debe llevar numeros")

    def test_contrasena_muy_comun_es_rechazada(self):
        datos = {**DATOS_VALIDOS, "password": "12345678", "password2": "12345678"}
        respuesta = self.client.post(reverse("registro"), datos)
        self.assertFalse(User.objects.filter(username="laura").exists())
        self.assertEqual(respuesta.status_code, 200)


class SesionYMascotasTests(TestCase):
    def setUp(self):
        self.usuario = User.objects.create_user("carlos", "carlos.rios@gmail.com", "ClaveSegura#2026")

    def test_login_correcto(self):
        respuesta = self.client.post(reverse("login"), {"username": "carlos", "password": "ClaveSegura#2026"})
        self.assertRedirects(respuesta, reverse("inicio"))

    def test_login_incorrecto_muestra_error(self):
        respuesta = self.client.post(reverse("login"), {"username": "carlos", "password": "mala"})
        self.assertContains(respuesta, "Usuario o contrasena incorrectos")

    def test_pagina_protegida_redirige_al_login_con_next(self):
        respuesta = self.client.get(reverse("perfil"))
        self.assertRedirects(respuesta, f"{reverse('login')}?next={reverse('perfil')}")

    def test_login_vuelve_a_la_pagina_solicitada(self):
        destino = reverse("perfil")
        respuesta = self.client.post(
            reverse("login"), {"username": "carlos", "password": "ClaveSegura#2026", "next": destino}
        )
        self.assertRedirects(respuesta, destino)

    def test_login_no_redirige_a_sitios_externos(self):
        respuesta = self.client.post(
            reverse("login"),
            {"username": "carlos", "password": "ClaveSegura#2026", "next": "https://sitio-externo.com/"},
        )
        self.assertRedirects(respuesta, reverse("inicio"))

    def test_logout_solo_acepta_post(self):
        self.client.force_login(self.usuario)
        self.assertEqual(self.client.get(reverse("logout")).status_code, 405)
        respuesta = self.client.post(reverse("logout"))
        self.assertRedirects(respuesta, reverse("inicio"))
        self.assertEqual(self.client.get(reverse("perfil")).status_code, 302)

    def test_registrar_mascota_valida(self):
        self.client.force_login(self.usuario)
        respuesta = self.client.post(
            reverse("nueva_mascota"),
            {"nombre": "Max", "especie": "PERRO", "raza": "Criollo", "edad_anios": "3"},
        )
        self.assertRedirects(respuesta, reverse("perfil"))
        self.assertTrue(Mascota.objects.filter(propietario=self.usuario, nombre="Max").exists())


class RolesTests(TestCase):
    def setUp(self):
        self.cliente_rol, self.admin_rol = crear_roles()
        self.cliente = User.objects.create_user("cliente", "cliente.prueba@gmail.com", "ClaveSegura#2026")
        self.cliente.groups.add(self.cliente_rol)
        self.admin = User.objects.create_user("admin1", "admin.tienda@gmail.com", "ClaveSegura#2026", is_staff=True)
        self.admin.groups.add(self.admin_rol)

    def test_crear_roles_es_idempotente(self):
        crear_roles()
        crear_roles()
        self.assertEqual(Group.objects.filter(name__in=[GRUPO_CLIENTE, GRUPO_ADMIN]).count(), 2)

    def test_es_administrador(self):
        self.assertTrue(es_administrador(self.admin))
        self.assertFalse(es_administrador(self.cliente))

    def test_cliente_no_puede_inicializar_datos(self):
        self.client.force_login(self.cliente)
        respuesta = self.client.get(reverse("inicializar"))
        self.assertRedirects(respuesta, reverse("inicio"))

    def test_administrador_si_puede_inicializar_datos(self):
        self.client.force_login(self.admin)
        respuesta = self.client.get(reverse("inicializar"))
        self.assertRedirects(respuesta, reverse("lista_productos"))