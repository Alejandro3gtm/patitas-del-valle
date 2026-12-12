'''Verifica que su sitio publicado responde bien y guarda la evidencia en verificacion_sitio.csv.

Uso:
    python verificar_sitio.py https://su-servicio.onrender.com

La primera visita puede tardar cerca de un minuto si el servicio gratuito estaba dormido: es normal.
'''
import csv
import sys
import time
import urllib.error
import urllib.request

if len(sys.argv) != 2:
    print("Uso: python verificar_sitio.py https://su-servicio.onrender.com")
    sys.exit(2)

base = sys.argv[1].rstrip("/")
# (direccion, codigo esperado, descripcion)
PRUEBAS = [
    ("/", 200, "Pagina de inicio"),
    ("/catalogo/", 200, "Catalogo de productos"),
    ("/catalogo/servicios/", 200, "Lista de servicios"),
    ("/usuarios/login/", 200, "Formulario de ingreso"),
    ("/admin/login/", 200, "Ingreso al panel de administracion"),
    ("/static/css/estilos.css", 200, "Archivo de diseno (estaticos con WhiteNoise)"),
    ("/mis-pedidos/", 302, "Pedidos sin sesion: debe enviar al ingreso (redireccion)"),
    ("/esta-ruta-no-existe/", 404, "Pagina 404 propia"),
]


class SinRedireccion(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


abridor = urllib.request.build_opener(SinRedireccion)
filas = []
for ruta, esperado, descripcion in PRUEBAS:
    inicio = time.time()
    try:
        with abridor.open(base + ruta, timeout=120) as respuesta:
            codigo = respuesta.status
    except urllib.error.HTTPError as error:
        codigo = error.code
    except (urllib.error.URLError, TimeoutError) as error:
        codigo = f"Sin respuesta ({error})"
    segundos = round(time.time() - inicio, 2)
    estado = "PASO" if codigo == esperado else "FALLO"
    filas.append([ruta, descripcion, esperado, codigo, segundos, estado])
    print(f"{estado:<6} {ruta:<28} esperado {esperado}  obtenido {codigo!s:<4} {segundos:>5} s   {descripcion}")

with open("verificacion_sitio.csv", "w", newline="", encoding="utf-8-sig") as f:
    escritor = csv.writer(f, delimiter=";")
    escritor.writerow(["Direccion", "Que se comprueba", "Codigo esperado", "Codigo obtenido", "Segundos", "Estado"])
    escritor.writerows(filas)
fallaron = sum(1 for fila in filas if fila[-1] == "FALLO")
print(f"\n{len(filas)} comprobaciones: {len(filas) - fallaron} pasaron, {fallaron} fallaron. Informe: verificacion_sitio.csv")
sys.exit(1 if fallaron else 0)