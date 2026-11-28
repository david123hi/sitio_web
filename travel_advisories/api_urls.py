from rest_framework.routers import SimpleRouter

from .api_views import AlertaViewSet

router = SimpleRouter()
router.register('alertas', AlertaViewSet, basename='api-alerta')

urlpatterns = router.urls