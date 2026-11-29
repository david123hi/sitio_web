from django.db.models import ProtectedError
from rest_framework import filters, viewsets
from rest_framework.exceptions import ValidationError

from api.permissions import PermisosPorRol, es_admin
from .models import Articulo, Categoria
from .serializers import ArticuloPublicSerializer, ArticuloSerializer, CategoriaSerializer


class _ProtegidoMixin:
    def perform_destroy(self, instance):
        try:
            instance.delete()
        except ProtectedError:
            raise ValidationError({'detalle': 'No se puede eliminar: tiene registros asociados.'})


class CategoriaViewSet(_ProtegidoMixin, viewsets.ModelViewSet):
    """Categorías del blog."""
    queryset = Categoria.objects.all()
    serializer_class = CategoriaSerializer
    permission_classes = [PermisosPorRol]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['nombre']


class ArticuloViewSet(viewsets.ModelViewSet):
    """Artículos del blog. Administrador ve el contenido completo; los demás perfiles solo el resumen."""
    queryset = Articulo.objects.select_related('categoria')
    permission_classes = [PermisosPorRol]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['titulo', 'autor', 'resumen']
    ordering_fields = ['id', 'titulo', 'fecha']

    def get_serializer_class(self):
        if getattr(self, 'swagger_fake_view', False) or es_admin(self.request):
            return ArticuloSerializer
        return ArticuloPublicSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        cat = self.request.query_params.get('categoria')
        return qs.filter(categoria_id=int(cat)) if cat and cat.isdigit() else qs
