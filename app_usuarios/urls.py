# rutas de autenticacion perfil y mascotas

from django.urls import path
from . import views

urlpatterns = [
    path("registro/", views.registro, name="registro"),
    path("login/", views.iniciar_sesion, name="login"),
    path("logout/", views.cerrar_sesion, name="logout"),
    path("perfil/", views.perfil, name="perfil"),
    path("mascotas/nueva/", views.nueva_mascota, name="nueva_mascota"),
    path("activar/<str:token>/", views.activar_cuenta, name="activar_cuenta"),
]