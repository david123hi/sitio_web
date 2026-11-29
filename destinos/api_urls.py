from rest_framework.routers import SimpleRouter
from .api_views import ContinenteViewSet, DestinoViewSet

router = SimpleRouter()
router.register('continentes', ContinenteViewSet, basename='api-continente')
router.register('destinos', DestinoViewSet, basename='api-destino')
urlpatterns = router.urls
