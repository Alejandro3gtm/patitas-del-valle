# comando de consola para poblar categorias productos y servicios iniciales

from django.core.management.base import BaseCommand
from app_catalogo.models import Categoria, Producto, Servicio


class Command(BaseCommand):
    help = "Carga datos iniciales de catalogo sin duplicar registros"

    def handle(self, *args, **options):
        cat_alimento, _ = Categoria.objects.get_or_create(
            nombre="Alimento",
            defaults={"descripcion": "Concentrados y snacks naturales"},
        )
        cat_higiene, _ = Categoria.objects.get_or_create(
            nombre="Higiene",
            defaults={"descripcion": "Shampoos, cepillos y cuidado diario"},
        )
        cat_accesorios, _ = Categoria.objects.get_or_create(
            nombre="Accesorios",
            defaults={"descripcion": "Collares, camas y juguetes"},
        )

        productos = [
            ("Concentrado Adulto Cordero 4kg", cat_alimento, 78000, 15, "Formula balanceada para perros adultos."),
            ("Arena Sanitaria Aglutinante 10kg", cat_higiene, 42000, 20, "Control de olores de larga duracion."),
            ("Pechera Ergonomica Ajustable", cat_accesorios, 54000, 12, "Material transpirable con bandas reflectivas."),
            ("Shampoo Avena Piel Sensible 500ml", cat_higiene, 32000, 18, "Limpieza suave sin lagrimas."),
        ]

        for nombre, categoria, precio, stock, descripcion in productos:
            Producto.objects.get_or_create(
                nombre=nombre,
                defaults={
                    "categoria": categoria,
                    "precio": precio,
                    "stock": stock,
                    "descripcion": descripcion,
                    "disponible": True,
                },
            )

        servicios = [
            ("Bano y Peluqueria Completa", "PELUQUERIA", 55000, 90, "Bano medicado, corte higienico y limpieza de oidos."),
            ("Consulta Veterinaria General", "VETERINARIA", 65000, 45, "Revision fisica completa y plan preventivo."),
            ("Paseo Recreativo 1 Hora", "PASEO", 25000, 60, "Recorrido guiado con hidratacion incluida."),
        ]

        for nombre, tipo, precio, duracion, descripcion in servicios:
            Servicio.objects.get_or_create(
                nombre=nombre,
                defaults={
                    "tipo": tipo,
                    "precio": precio,
                    "duracion_minutos": duracion,
                    "descripcion": descripcion,
                    "activo": True,
                },
            )

        self.stdout.write(self.style.SUCCESS("Catalogo inicial cargado correctamente."))