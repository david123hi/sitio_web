from rest_framework import filters, viewsets

from api.permissions import PermisosPorRol, es_admin
from blog.api_views import _ProtegidoMixin
from .models import Restaurante, TipoCocina
from .serializers import RestaurantePublicSerializer, RestauranteSerializer, TipoCocinaSerializer


class TipoCocinaViewSet(_ProtegidoMixin, viewsets.ModelViewSet):
    """Tipos de cocina."""
    queryset = TipoCocina.objects.all()
    serializer_class = TipoCocinaSerializer
    permission_classes = [PermisosPorRol]
    filter_backends = [filters.SearchFilter]
    search_fields = ['nombre']


class RestauranteViewSet(_ProtegidoMixin, viewsets.ModelViewSet):
    """Restaurantes. Solo el Administrador ve la dirección."""
    queryset = Restaurante.objects.select_related('tipo_cocina')
    permission_classes = [PermisosPorRol]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['nombre', 'ciudad']
    ordering_fields = ['id', 'nombre', 'calificacion']

    def get_serializer_class(self):
        if getattr(self, 'swagger_fake_view', False) or es_admin(self.request):
            return RestauranteSerializer
        return RestaurantePublicSerializer
