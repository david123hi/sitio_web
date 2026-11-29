from rest_framework import filters, viewsets

from api.permissions import PermisosPorRol, es_admin
from blog.api_views import _ProtegidoMixin
from .models import Continente, Destino
from .serializers import ContinenteSerializer, DestinoPublicSerializer, DestinoSerializer


class ContinenteViewSet(_ProtegidoMixin, viewsets.ModelViewSet):
    """Continentes."""
    queryset = Continente.objects.all()
    serializer_class = ContinenteSerializer
    permission_classes = [PermisosPorRol]
    filter_backends = [filters.SearchFilter]
    search_fields = ['nombre']


class DestinoViewSet(_ProtegidoMixin, viewsets.ModelViewSet):
    """Destinos. Solo el Administrador ve los precios."""
    queryset = Destino.objects.select_related('continente')
    permission_classes = [PermisosPorRol]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['nombre', 'pais']
    ordering_fields = ['id', 'nombre', 'pais']

    def get_serializer_class(self):
        if getattr(self, 'swagger_fake_view', False) or es_admin(self.request):
            return DestinoSerializer
        return DestinoPublicSerializer
