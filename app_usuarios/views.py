# vistas de autenticacion perfil y mascotas

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .models import Mascota, Perfil
from .permisos import crear_roles

CAMPOS_FORM = ("username", "first_name", "last_name", "email", "telefono", "direccion", "barrio")


def revisar_datos_registro(datos, clave1, clave2):
    lista_errores = []

    # limpia espacios sobrantes dentro y fuera de cada campo
    usuario_limpio = " ".join(datos["username"].split())
    nombre_limpio = " ".join(datos["first_name"].split())
    apellido_limpio = " ".join(datos["last_name"].split())
    correo_limpio = datos["email"].strip()
    telefono_limpio = datos["telefono"].strip()

    if not usuario_limpio:
        lista_errores.append("Debes escribir un nombre de usuario")
    elif len(usuario_limpio) > 150:
        lista_errores.append("El nombre de usuario es muy largo")
    elif User.objects.filter(username__iexact=usuario_limpio).exists():
        lista_errores.append("Ese nombre de usuario ya existe")

    if not nombre_limpio:
        lista_errores.append("El nombre es obligatorio")

    if not apellido_limpio:
        lista_errores.append("El apellido es obligatorio")

    if not correo_limpio or "@" not in correo_limpio or "." not in correo_limpio.split("@")[-1]:
        lista_errores.append("Ingresa un correo electronico valido")
    elif User.objects.filter(email__iexact=correo_limpio).exists():
        lista_errores.append("Ya hay una cuenta registrada con ese correo")

    if telefono_limpio and not telefono_limpio.isdigit():
        lista_errores.append("El telefono solo debe llevar numeros")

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
    datos["telefono"] = telefono_limpio
    datos["direccion"] = " ".join(datos["direccion"].split())
    datos["barrio"] = " ".join(datos["barrio"].split())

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
            rol_cliente, _ = crear_roles()
            nuevo_usuario.groups.add(rol_cliente)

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


@login_required
def perfil(request):
    perfil_usuario, _ = Perfil.objects.get_or_create(usuario=request.user)
    mis_mascotas = Mascota.objects.filter(propietario=request.user)
    return render(request, "app_usuarios/perfil.html", {"perfil": perfil_usuario, "mascotas": mis_mascotas})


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