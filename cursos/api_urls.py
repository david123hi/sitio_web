from rest_framework.routers import SimpleRouter
from .api_views import AreaViewSet, CursoViewSet

router = SimpleRouter()
router.register('areas', AreaViewSet, basename='api-area')
router.register('cursos', CursoViewSet, basename='api-curso')
urlpatterns = router.urls
