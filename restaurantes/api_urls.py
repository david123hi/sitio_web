from rest_framework.routers import SimpleRouter
from .api_views import RestauranteViewSet, TipoCocinaViewSet

router = SimpleRouter()
router.register('tipos-cocina', TipoCocinaViewSet, basename='api-tipo-cocina')
router.register('restaurantes', RestauranteViewSet, basename='api-restaurante')
urlpatterns = router.urls
