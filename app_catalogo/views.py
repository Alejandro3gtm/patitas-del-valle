# vistas del catalogo de productos y servicios

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from app_usuarios.permisos import crear_roles, solo_administradores

from .models import Categoria, Producto, Servicio


def lista_productos(request):
    productos = Producto.objects.filter(disponible=True).select_related("categoria")
    categorias = Categoria.objects.all()

    cat_seleccionada = request.GET.get("categoria", "")
    termino = request.GET.get("q", "").strip()

    if cat_seleccionada.isdigit():
        productos = productos.filter(categoria_id=int(cat_seleccionada))
    if termino:
        productos = productos.filter(nombre__icontains=termino)

    contexto = {
        "productos": productos,
        "categorias": categorias,
        "categoria_id": cat_seleccionada,
        "busqueda": termino,
    }
    return render(request, "app_catalogo/productos.html", contexto)


def detalle_producto(request, id):
    producto = get_object_or_404(Producto, id=id, disponible=True)
    return render(request, "app_catalogo/producto_detalle.html", {"producto": producto})


def lista_servicios(request):
    servicios = Servicio.objects.filter(activo=True)
    return render(request, "app_catalogo/servicios.html", {"servicios": servicios})


@login_required
@solo_administradores
def inicializar(request):
    # crea roles base y carga categorias productos y servicios iniciales
    crear_roles()

    categorias_mapa = {}
    datos_categorias = [
        ("Alimento", "Concentrados y snacks nutritivos para perros y gatos"),
        ("Juguetes", "Entretenimiento y ejercicio para todas las edades"),
        ("Accesorios", "Collares, correas, camas y articulos de paseo"),
        ("Higiene", "Shampoo, cepillos y cuidado diario"),
    ]
    for nombre, desc in datos_categorias:
        cat, _ = Categoria.objects.get_or_create(nombre=nombre, defaults={"descripcion": desc})
        categorias_mapa[nombre] = cat

    datos_productos = [
        ("Concentrado adulto raza mediana 8 kg", "Alimento", 135000, 25, "Alimento balanceado para perros adultos"),
        ("Concentrado gatito 3 kg", "Alimento", 78000, 18, "Nutricion completa para gatos en crecimiento"),
        ("Snacks dentales para perro", "Alimento", 24000, 40, "Ayudan a mantener limpios los dientes mientras mastican"),
        ("Pelota de caucho resistente", "Juguetes", 15000, 60, "Ideal para jugar en parques y exteriores"),
        ("Rascador de carton para gato", "Juguetes", 32000, 3, "Protege los muebles y entretiene a tu gato"),
        ("Cuerda trenzada para morder", "Juguetes", 12000, 0, "Algodon resistente para perros pequenos y medianos"),
        ("Collar ajustable con placa", "Accesorios", 28000, 35, "Collar de nailon comodo con placa identificadora"),
        ("Correa retractil 5 metros", "Accesorios", 54000, 12, "Paseos seguros con freno de control rapido"),
        ("Cama acolchada mediana", "Accesorios", 98000, 4, "Base antideslizante y tela suave lavable"),
        ("Shampoo hipoalergenico 500 ml", "Higiene", 36000, 22, "Formula suave para piel sensible en perros y gatos"),
        ("Cepillo desenredante", "Higiene", 21000, 30, "Retira pelo muerto y nudos sin lastimar"),
        ("Arena sanitaria 10 kg", "Higiene", 42000, 15, "Control de olores y facil aglomeracion"),
    ]
    for nombre, cat_nombre, precio, stock, desc in datos_productos:
        Producto.objects.get_or_create(
            nombre=nombre,
            defaults={
                "categoria": categorias_mapa[cat_nombre],
                "precio": precio,
                "stock": stock,
                "descripcion": desc,
            },
        )

    datos_servicios = [
        ("Bano y corte canino", "PELUQUERIA", 65000, 90, "Bano completo, secado, corte de pelo y limpieza de unas"),
        ("Bano higienico para gatos", "PELUQUERIA", 55000, 60, "Atencion tranquila con productos especiales para felinos"),
        ("Consulta veterinaria general", "VETERINARIA", 70000, 30, "Valoracion clinica general y recomendaciones"),
        ("Vacunacion y desparasitacion", "VETERINARIA", 60000, 30, "Aplicacion segun esquema preventivo vigente"),
        ("Paseo de una hora", "PASEO", 25000, 60, "Recorrido supervisado por zonas verdes cercanas"),
    ]
    for nombre, tipo, precio, duracion, desc in datos_servicios:
        Servicio.objects.get_or_create(
            nombre=nombre,
            defaults={"tipo": tipo, "precio": precio, "duracion_minutos": duracion, "descripcion": desc},
        )

    messages.success(request, "Datos iniciales cargados correctamente en el catalogo")
    return redirect("lista_productos")