# vistas de autenticacion activacion por correo perfil y mascotas

import logging

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core import signing
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.core.validators import validate_email
from django.db import transaction
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.html import escape
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .models import Mascota, Perfil
from .permisos import crear_roles

CAMPOS_FORM = ("username", "first_name", "last_name", "email", "email2", "telefono", "direccion", "barrio")
SALT_ACTIVACION = "patitas-activar-cuenta"

logger = logging.getLogger(__name__)


def revisar_datos_registro(datos, clave1, clave2):
    lista_errores = []

    # limpia espacios sobrantes dentro y fuera de cada campo
    usuario_limpio = " ".join(datos["username"].split())
    nombre_limpio = " ".join(datos["first_name"].split())
    apellido_limpio = " ".join(datos["last_name"].split())
    correo_limpio = "".join(datos["email"].split()).lower()
    correo2_limpio = "".join(datos["email2"].split()).lower()
    telefono_limpio = "".join(datos["telefono"].split())
    direccion_limpia = " ".join(datos["direccion"].split())
    barrio_crudo = datos.get("barrio", "")
    barrio_limpio = " ".join(barrio_crudo.split())

    if not usuario_limpio:
        lista_errores.append("Debes escribir un nombre de usuario")
    elif len(usuario_limpio) < 3 or len(usuario_limpio) > 150:
        lista_errores.append("El nombre de usuario debe tener entre 3 y 150 caracteres")
    elif User.objects.filter(username__iexact=usuario_limpio).exists():
        lista_errores.append("Ese nombre de usuario ya existe")

    if not nombre_limpio:
        lista_errores.append("El nombre es obligatorio")
    elif len(nombre_limpio) > 150:
        lista_errores.append("El nombre es muy largo")

    if not apellido_limpio:
        lista_errores.append("El apellido es obligatorio")
    elif len(apellido_limpio) > 150:
        lista_errores.append("El apellido es muy largo")

    try:
        validate_email(correo_limpio)
        correo_valido = len(correo_limpio) <= 254
    except ValidationError:
        correo_valido = False

    if not correo_valido:
        lista_errores.append("Debes ingresar un correo electronico valido")
    elif not correo2_limpio:
        lista_errores.append("Debes confirmar tu correo electronico")
    elif correo_limpio != correo2_limpio:
        lista_errores.append("Los correos electronicos no coinciden")
    elif User.objects.filter(email__iexact=correo_limpio).exists():
        lista_errores.append("Ya hay una cuenta registrada con ese correo")

    if not telefono_limpio:
        lista_errores.append("El telefono es obligatorio")
    elif not telefono_limpio.isdigit():
        lista_errores.append("El telefono solo debe llevar numeros")
    elif not 7 <= len(telefono_limpio) <= 15:
        lista_errores.append("El telefono debe tener entre 7 y 15 numeros")

    if barrio_crudo and not barrio_limpio:
        lista_errores.append("El barrio no puede contener solo espacios en blanco")
    elif barrio_limpio:
        if len(barrio_limpio) > 80:
            lista_errores.append("El barrio es muy largo (maximo 80 caracteres)")
        elif not any(c.isalnum() for c in barrio_limpio):
            lista_errores.append("Ingresa un barrio valido")

    if not direccion_limpia:
        lista_errores.append("La direccion de entrega es obligatoria")
    elif len(direccion_limpia) < 5 or len(direccion_limpia) > 200:
        lista_errores.append("La direccion debe tener entre 5 y 200 caracteres")
    elif not (any(c.isalpha() for c in direccion_limpia) and any(c.isdigit() for c in direccion_limpia)):
        lista_errores.append("Ingresa una direccion valida con letras y numeros (ej. Calle 5 # 10-20)")

    if not clave1 or not clave2:
        lista_errores.append("Debes escribir y confirmar tu contrasena")
    elif clave1 != clave2:
        lista_errores.append("Las contrasenas no coinciden")
    else:
        try:
            validate_password(clave1)
        except ValidationError as err:
            lista_errores.extend(err.messages)

    # guarda los valores ya limpios de vuelta en el diccionario
    datos["username"] = usuario_limpio
    datos["first_name"] = nombre_limpio
    datos["last_name"] = apellido_limpio
    datos["email"] = correo_limpio
    datos["email2"] = correo2_limpio
    datos["telefono"] = telefono_limpio
    datos["direccion"] = direccion_limpia
    datos["barrio"] = barrio_limpio

    return lista_errores


def enviar_correo_activacion(request, usuario):
    # genera un token firmado con el id del usuario
    token = signing.dumps({"uid": usuario.pk}, salt=SALT_ACTIVACION)
    ruta_activacion = reverse("activar_cuenta", args=[token])
    enlace_activacion = request.build_absolute_uri(ruta_activacion)

    asunto = "Activa tu cuenta en Patitas del Valle"
    cuerpo = (
        f"Hola {usuario.first_name},\n\n"
        f"Gracias por registrarte en Patitas del Valle.\n"
        f"Abre el siguiente enlace para activar tu cuenta (vence en 2 dias):\n"
        f"{enlace_activacion}\n\n"
        f"Si no solicitaste este registro, ignora este mensaje."
    )
    cuerpo_html = (
        f"<p>Hola {escape(usuario.first_name)},</p>"
        f"<p>Gracias por registrarte en Patitas del Valle.</p>"
        f'<p><a href="{enlace_activacion}">Activar mi cuenta</a> (el enlace vence en 2 dias)</p>'
        f"<p>Si no solicitaste este registro, ignora este mensaje.</p>"
    )
    remitente = getattr(settings, "DEFAULT_FROM_EMAIL", None) or "no-reply@patitasdelvalle.local"
    send_mail(asunto, cuerpo, remitente, [usuario.email], html_message=cuerpo_html, fail_silently=False)


def registro(request):
    if request.user.is_authenticated:
        return redirect("inicio")

    errores = []
    datos = {}

    if request.method == "POST":
        datos = {campo: request.POST.get(campo, "") for campo in CAMPOS_FORM}
        clave1 = request.POST.get("password", "")
        clave2 = request.POST.get("password2", "")
        errores = revisar_datos_registro(datos, clave1, clave2)

        if not errores:
            try:
                # si el correo falla, se deshace todo y no queda una cuenta huerfana
                with transaction.atomic():
                    nuevo_usuario = User.objects.create_user(
                        username=datos["username"],
                        email=datos["email"],
                        password=clave1,
                        first_name=datos["first_name"],
                        last_name=datos["last_name"],
                        is_active=False,
                    )
                    Perfil.objects.create(
                        usuario=nuevo_usuario,
                        telefono=datos["telefono"],
                        direccion=datos["direccion"],
                        barrio=datos["barrio"],
                    )
                    rol_cliente, _ = crear_roles()
                    nuevo_usuario.groups.add(rol_cliente)
                    enviar_correo_activacion(request, nuevo_usuario)
            except Exception:
                logger.exception("No se pudo completar el registro")
                errores.append("No pudimos enviar el correo de activacion. Intenta de nuevo en unos minutos")
            else:
                messages.info(
                    request,
                    f"Te enviamos un enlace de activacion a {nuevo_usuario.email}. Abrelo para activar tu cuenta.",
                )
                return render(request, "app_usuarios/activacion_pendiente.html", {"correo": nuevo_usuario.email})

    return render(request, "app_usuarios/registro.html", {"errores": errores, "datos": datos})


def activar_cuenta(request, token):
    try:
        # vence a los 2 dias (172800 segundos)
        carga = signing.loads(token, salt=SALT_ACTIVACION, max_age=172800)
        usuario = User.objects.get(pk=carga["uid"])
    except (signing.BadSignature, User.DoesNotExist, KeyError, TypeError, ValueError):
        messages.error(request, "El enlace de activacion no es valido o ya expiro.")
        return redirect("login")

    if usuario.is_active:
        messages.info(request, "Tu cuenta ya estaba activa. Inicia sesion.")
        return redirect("login")

    usuario.is_active = True
    usuario.save(update_fields=["is_active"])
    messages.success(request, "Tu cuenta ya esta activa. Ahora puedes iniciar sesion.")
    return redirect("login")


def iniciar_sesion(request):
    if request.user.is_authenticated:
        return redirect("inicio")

    siguiente = request.POST.get("next") or request.GET.get("next", "")
    aviso_error = None

    if request.method == "POST":
        usuario = authenticate(
            request,
            username=request.POST.get("username", "").strip(),
            password=request.POST.get("password", ""),
        )
        if usuario is not None:
            login(request, usuario)
            messages.success(request, f"Hola de nuevo {usuario.first_name or usuario.username}")
            url_segura = url_has_allowed_host_and_scheme(
                siguiente,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            )
            if siguiente and url_segura:
                return redirect(siguiente)
            return redirect("inicio")

        # si el usuario existe pero aun no ha activado su correo
        usuario_inactivo = User.objects.filter(username__iexact=request.POST.get("username", "").strip()).first()
        if usuario_inactivo and not usuario_inactivo.is_active:
            aviso_error = "Tu cuenta aun no esta activada. Revisa el enlace enviado a tu correo."
        else:
            aviso_error = "Usuario o contrasena incorrectos"

    return render(request, "app_usuarios/login.html", {"error": aviso_error, "siguiente": siguiente})


@require_POST
def cerrar_sesion(request):
    logout(request)
    messages.info(request, "Cerraste sesion correctamente")
    return redirect("inicio")


@login_required
def perfil(request):
    perfil_usuario, _ = Perfil.objects.get_or_create(usuario=request.user)
    errores = []

    if request.method == "POST":
        telefono_limpio = "".join(request.POST.get("telefono", "").split())
        barrio_crudo = request.POST.get("barrio", "")
        barrio_limpio = " ".join(barrio_crudo.split())
        direccion_limpia = " ".join(request.POST.get("direccion", "").split())

        if not telefono_limpio:
            errores.append("El telefono es obligatorio")
        elif not telefono_limpio.isdigit() or not (7 <= len(telefono_limpio) <= 15):
            errores.append("Ingresa un telefono valido de 7 a 15 digitos")

        if barrio_crudo and not barrio_limpio:
            errores.append("El barrio no puede contener solo espacios en blanco")
        elif barrio_limpio and len(barrio_limpio) > 80:
            errores.append("El barrio es muy largo (maximo 80 caracteres)")
        elif barrio_limpio and not any(c.isalnum() for c in barrio_limpio):
            errores.append("Ingresa un barrio valido")

        if not direccion_limpia:
            errores.append("La direccion de entrega es obligatoria")
        elif len(direccion_limpia) < 5 or len(direccion_limpia) > 200:
            errores.append("La direccion debe tener entre 5 y 200 caracteres")
        elif not (any(c.isalpha() for c in direccion_limpia) and any(c.isdigit() for c in direccion_limpia)):
            lista_msg = "Ingresa una direccion valida con letras y numeros (ej. Calle 5 # 10-20)"
            errores.append(lista_msg)

        if not errores:
            perfil_usuario.telefono = telefono_limpio
            perfil_usuario.barrio = barrio_limpio
            perfil_usuario.direccion = direccion_limpia
            perfil_usuario.save()
            messages.success(request, "Perfil actualizado correctamente.")
            return redirect("perfil")

    mis_mascotas = Mascota.objects.filter(propietario=request.user)
    return render(
        request,
        "app_usuarios/perfil.html",
        {
            "perfil": perfil_usuario,
            "mascotas": mis_mascotas,
            "errores": errores,
        },
    )


@login_required
def nueva_mascota(request):
    errores = []
    datos = {}

    if request.method == "POST":
        datos = {campo: request.POST.get(campo, "").strip() for campo in ("nombre", "especie", "raza", "edad_anios")}
        datos["nombre"] = " ".join(datos["nombre"].split())
        datos["raza"] = " ".join(datos["raza"].split())
        especies_permitidas = [clave for clave, _ in Mascota.OPCIONES_ESPECIE]

        if not datos["nombre"]:
            errores.append("Debes escribir el nombre de la mascota")
        if datos["especie"] not in especies_permitidas:
            errores.append("Selecciona una especie valida")
        if not datos["edad_anios"].isdigit() or int(datos["edad_anios"]) > 40:
            errores.append("La edad debe ser un numero entre 0 y 40")

        if not errores:
            Mascota.objects.create(
                propietario=request.user,
                nombre=datos["nombre"],
                especie=datos["especie"],
                raza=datos["raza"],
                edad_anios=int(datos["edad_anios"]),
            )
            messages.success(request, f"{datos['nombre']} fue agregada a tus mascotas")
            return redirect("perfil")

    return render(
        request,
        "app_usuarios/mascota_form.html",
        {"errores": errores, "datos": datos, "especies": Mascota.OPCIONES_ESPECIE},
    )