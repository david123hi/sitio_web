"""
config/urls.py

Archivo de rutas PRINCIPAL del proyecto.
Actúa como punto de entrada y delega (mediante include()) las rutas
de cada aplicación a su propio archivo urls.py.

Evaluación N°3: se elimina la ruta /admin/. Toda la administración del
sistema se hace desde las interfaces propias (Django Templates).
Si en algún momento se necesitara Django Admin solo para soporte técnico,
basta con volver a agregar:  path('admin/', admin.site.urls)
"""

from django.urls import path, include
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from api.schema import TokenObtenerView, TokenRenovarView

urlpatterns = [
    path('operaciones/', include('operaciones.urls')),
    # Autenticación, dashboards y gestión de usuarios
    path('cuentas/', include('cuentas.urls')),

    # Cada app tiene su propio urls.py. Aquí solo se "conectan".
    # La app "blog" se monta en la raíz del sitio (incluye la página de inicio).
    path('', include('blog.urls')),
    path('destinos/', include('destinos.urls')),
    path('cursos/', include('cursos.urls')),
    path('restaurantes/', include('restaurantes.urls')),
    path('viajes/', include('travelers.urls')),
    path('travel_advisories/', include('travel_advisories.urls')),
    # Evaluación N°4: API RESTful con DRF + JWT + Swagger
    path('api/token/', TokenObtenerView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRenovarView.as_view(), name='token_refresh'),
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/blog/', include('blog.api_urls')),
    path('api/destinos/', include('destinos.api_urls')),
    path('api/restaurantes/', include('restaurantes.api_urls')),
    path('api/cursos/', include('cursos.api_urls')),
    path('api/operaciones/', include('operaciones.api_urls')),
    path('api/viajes/', include('travelers.api_urls')),
    path('api/alertas/', include('travel_advisories.api_urls')),
]

handler404 = 'api.exceptions.json_404'
handler500 = 'api.exceptions.json_500'
