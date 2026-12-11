# rutas del modulo de citas

from django.urls import path
from . import views

urlpatterns = [
    path("agendar/", views.agendar_cita, name="agendar_cita"),
    path("mis-citas/", views.mis_citas, name="mis_citas"),
    path("cancelar/<int:id>/", views.cancelar_cita, name="cancelar_cita"),
]