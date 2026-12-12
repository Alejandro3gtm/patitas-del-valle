# enrutamiento principal del proyecto

from http import server

from http import server

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path, re_path

from . import views

admin.site.site_header = "Patitas del Valle - Administracion"
admin.site.site_title = "Patitas del Valle"
admin.site.index_title = "Panel administrativo"

handler404 = "pr_patitas.views.pagina_no_encontrada"
handler500 = "pr_patitas.views.error_servidor"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", views.inicio, name="inicio"),
    path("usuarios/", include("app_usuarios.urls")),
    path("catalogo/", include("app_catalogo.urls")),
    path("tienda/", include("app_pedidos.urls")),
    path("agenda/", include("app_agenda.urls")),
    re_path(r'^media/(?P<path>.*)$', server, {'document_root': settings.MEDIA_ROOT}),

]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)