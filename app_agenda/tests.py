# pruebas de agendamiento horario y control de cruces

from datetime import date, timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from app_catalogo.models import Servicio
from app_usuarios.models import Mascota
from .models import Cita


class AgendaTests(TestCase):
    def setUp(self):
        self.usuario = User.objects.create_user(username="mateo", password="ClaveSegura2026!")
        self.mascota = Mascota.objects.create(propietario=self.usuario, nombre="Luna", especie="GATO")
        self.servicio = Servicio.objects.create(
            nombre="Bano felino",
            tipo="PELUQUERIA",
            precio=50000,
            duracion_minutos=60,
        )
        # busca el proximo dia habil que no sea domingo
        candidato = date.today() + timedelta(days=2)
        if candidato.weekday() == 6:
            candidato += timedelta(days=1)
        self.fecha_habil = candidato.strftime("%Y-%m-%d")

    def test_agendar_cita_valida_y_evitar_cruce_de_horario(self):
        self.client.login(username="mateo", password="ClaveSegura2026!")
        datos_cita = {
            "mascota": str(self.mascota.id),
            "servicio": str(self.servicio.id),
            "fecha": self.fecha_habil,
            "hora": "10:00",
            "observaciones": "Es muy tranquila",
        }

        primera = self.client.post(reverse("agendar_cita"), datos_cita)
        self.assertRedirects(primera, reverse("ver_carrito"))
        self.assertEqual(Cita.objects.count(), 1)

        segunda = self.client.post(reverse("agendar_cita"), datos_cita)
        self.assertEqual(segunda.status_code, 200)
        self.assertEqual(Cita.objects.count(), 1)