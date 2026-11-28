from rest_framework.routers import SimpleRouter

from .api_views import ParticipacionViewSet, ViajeroViewSet, ViajeViewSet

router = SimpleRouter()
router.register('viajeros', ViajeroViewSet, basename='api-viajero')
router.register('viajes', ViajeViewSet, basename='api-viaje')
router.register('participaciones', ParticipacionViewSet, basename='api-participacion')

urlpatterns = router.urls