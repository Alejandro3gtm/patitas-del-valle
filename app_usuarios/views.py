# vistas de autenticacion de usuarios

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .models import Perfil

CAMPOS_FORM = ("username", "first_name", "last_name", "email", "telefono", "direccion", "barrio")


def revisar_datos_registro(datos, clave1, clave2):
    # valida los campos del registro y devuelve lista de errores
    lista_errores = []

    if not datos["username"]:
        lista_errores.append("Debes escribir un nombre de usuario")
    elif len(datos["username"]) > 150:
        lista_errores.append("El nombre de usuario es muy largo")
    elif User.objects.filter(username__iexact=datos["username"]).exists():
        lista_errores.append("Ese nombre de usuario ya existe")

    if not datos["first_name"]:
        lista_errores.append("El nombre es obligatorio")

    correo = datos["email"]
    if "@" not in correo or "." not in correo.split("@")[-1]:
        lista_errores.append("Ingresa un correo electronico valido")
    elif User.objects.filter(email__iexact=correo).exists():
        lista_errores.append("Ya hay una cuenta registrada con ese correo")

    if datos["telefono"] and not datos["telefono"].isdigit():
        lista_errores.append("El telefono solo debe llevar numeros")

    if clave1 != clave2:
        lista_errores.append("Las contrasenas no coinciden")
    else:
        try:
            validate_password(clave1)
        except ValidationError as err:
            lista_errores.extend(err.messages)

    return lista_errores


def registro(request):
    if request.user.is_authenticated:
        return redirect("inicio")

    errores = []
    datos = {}

    if request.method == "POST":
        datos = {campo: request.POST.get(campo, "").strip() for campo in CAMPOS_FORM}
        clave1 = request.POST.get("password", "")
        clave2 = request.POST.get("password2", "")
        errores = revisar_datos_registro(datos, clave1, clave2)

        if not errores:
            nuevo_usuario = User.objects.create_user(
                username=datos["username"],
                email=datos["email"],
                password=clave1,
                first_name=datos["first_name"],
                last_name=datos["last_name"],
            )
            Perfil.objects.create(
                usuario=nuevo_usuario,
                telefono=datos["telefono"],
                direccion=datos["direccion"],
                barrio=datos["barrio"],
            )

            login(request, nuevo_usuario)
            messages.success(request, f"Bienvenido {nuevo_usuario.first_name}, tu cuenta ya quedo lista")
            return redirect("inicio")

    return render(request, "app_usuarios/registro.html", {"errores": errores, "datos": datos})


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
        aviso_error = "Usuario o contrasena incorrectos"

    return render(request, "app_usuarios/login.html", {"error": aviso_error, "siguiente": siguiente})


@require_POST
def cerrar_sesion(request):
    logout(request)
    messages.info(request, "Cerraste sesion correctamente")
    return redirect("inicio")