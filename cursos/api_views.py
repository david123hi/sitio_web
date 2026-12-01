from rest_framework import filters, viewsets

from api.permissions import PermisosPorRol, es_admin
from blog.api_views import _ProtegidoMixin
from .models import Area, Curso
from .serializers import AreaSerializer, CursoPublicSerializer, CursoSerializer


class AreaViewSet(_ProtegidoMixin, viewsets.ModelViewSet):
    """Áreas de conocimiento."""
    queryset = Area.objects.all()
    serializer_class = AreaSerializer
    permission_classes = [PermisosPorRol]
    filter_backends = [filters.SearchFilter]
    search_fields = ['nombre']


class CursoViewSet(_ProtegidoMixin, viewsets.ModelViewSet):
    """Cursos. Solo el Administrador ve el precio."""
    queryset = Curso.objects.select_related('area')
    permission_classes = [PermisosPorRol]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['titulo', 'instructor']
    ordering_fields = ['id', 'titulo', 'duracion_horas']

    def get_serializer_class(self):
        if getattr(self, 'swagger_fake_view', False) or es_admin(self.request):
            return CursoSerializer
        return CursoPublicSerializer
