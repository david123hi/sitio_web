from rest_framework.routers import SimpleRouter
from .api_views import ReservaDestinoViewSet

router = SimpleRouter()
router.register('reservas-destino', ReservaDestinoViewSet, basename='api-reserva-destino')
urlpatterns = router.urls
