# vistas para agendar y gestionar citas de mascotas

from datetime import datetime, time

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from app_catalogo.models import Servicio
from app_pedidos import carrito
from app_usuarios.models import Mascota
from .models import Cita

HORA_INICIO = time(8, 0)
HORA_FIN = time(17, 0)


def revisar_cita(usuario, datos):
    errores = []
    mascota = None
    servicio = None
    fecha_hora_final = None

    mascota_id = datos.get("mascota", "")
    servicio_id = datos.get("servicio", "")
    fecha_txt = datos.get("fecha", "")
    hora_txt = datos.get("hora", "")

    if mascota_id.isdigit():
        mascota = Mascota.objects.filter(id=int(mascota_id), propietario=usuario).first()
    if mascota is None:
        errores.append("Selecciona una de tus mascotas")

    if servicio_id.isdigit():
        servicio = Servicio.objects.filter(id=int(servicio_id), activo=True).first()
    if servicio is None:
        errores.append("Selecciona un servicio disponible")

    try:
        fecha_obj = datetime.strptime(fecha_txt, "%Y-%m-%d").date()
        hora_obj = datetime.strptime(hora_txt, "%H:%M").time()
        combinada = datetime.combine(fecha_obj, hora_obj)
        fecha_hora_final = timezone.make_aware(combinada, timezone.get_current_timezone())

        if fecha_hora_final <= timezone.now():
            errores.append("La fecha y hora de la cita deben ser posteriores al momento actual")
        if fecha_obj.weekday() == 6:
            errores.append("No se atienden citas los domingos")
        if not (HORA_INICIO <= hora_obj <= HORA_FIN):
            errores.append("El horario de atencion es de 8:00 a.m. a 5:00 p.m.")
    except ValueError:
        errores.append("Ingresa una fecha y hora validas")

    if not errores and servicio and fecha_hora_final:
        cruce = Cita.objects.filter(
            servicio=servicio,
            fecha_hora=fecha_hora_final,
            estado__in=["SOLICITADA", "CONFIRMADA"],
        ).exists()
        if cruce:
            errores.append("Ese horario ya se encuentra ocupado para este servicio")

    return errores, mascota, servicio, fecha_hora_final


@login_required
def agendar_cita(request):
    mascotas = Mascota.objects.filter(propietario=request.user)
    if not mascotas.exists():
        messages.warning(request, "Primero registra al menos una mascota antes de pedir una cita")
        return redirect("nueva_mascota")

    servicios = Servicio.objects.filter(activo=True)
    errores = []
    datos = {"servicio": request.GET.get("servicio", "")}

    if request.method == "POST":
        datos = {
            campo: request.POST.get(campo, "").strip()
            for campo in ("mascota", "servicio", "fecha", "hora", "observaciones")
        }
        errores, mascota, servicio, fecha_hora = revisar_cita(request.user, datos)

        if not errores:
            nueva_cita = Cita.objects.create(
                cliente=request.user,
                mascota=mascota,
                servicio=servicio,
                fecha_hora=fecha_hora,
                observaciones=datos["observaciones"],
            )
            carrito.agregar_cita_al_carrito(request, nueva_cita)
            messages.success(request, f"Cita agendada para {mascota.nombre} y agregada al carrito")
            return redirect("ver_carrito")

    contexto = {
        "mascotas": mascotas,
        "servicios": servicios,
        "errores": errores,
        "datos": datos,
    }
    return render(request, "app_agenda/agendar.html", contexto)


@login_required
def mis_citas(request):
    if request.user.is_staff:
        citas = Cita.objects.all().select_related("cliente", "mascota", "servicio")
    else:
        citas = Cita.objects.filter(cliente=request.user).select_related("mascota", "servicio")
    return render(request, "app_agenda/mis_citas.html", {"citas": citas})


@login_required
@require_POST
def cancelar_cita(request, id):
    if request.user.is_staff:
        cita = get_object_or_404(Cita, id=id)
    else:
        cita = get_object_or_404(Cita, id=id, cliente=request.user)
    if cita.estado in ("SOLICITADA", "CONFIRMADA"):
        cita.estado = "CANCELADA"
        cita.save(update_fields=["estado"])
        carrito.quitar_cita_del_carrito(request, cita.id)
        messages.info(request, "La cita fue cancelada")
    else:
        messages.error(request, "Esta cita ya no se puede cancelar")
    return redirect("mis_citas")