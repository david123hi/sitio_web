from rest_framework.routers import SimpleRouter
from .api_views import ArticuloViewSet, CategoriaViewSet

router = SimpleRouter()
router.register('categorias', CategoriaViewSet, basename='api-categoria')
router.register('articulos', ArticuloViewSet, basename='api-articulo')
urlpatterns = router.urls
