from rest_framework import filters, viewsets

from travelers.permissions import PermisosPorRol

from .models import Alerta
from .serializers import AlertaSerializer


class AlertaViewSet(viewsets.ModelViewSet):
    """Mantenedor de alertas de viaje, con sus requisitos de vacuna anidados."""
    queryset = (Alerta.objects
                .select_related('pais')
                .prefetch_related('requisitos_vacunas__vacuna'))
    serializer_class = AlertaSerializer
    permission_classes = [PermisosPorRol]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['titulo', 'descripcion', 'pais__nombre']
    ordering_fields = ['id', 'titulo', 'nivel', 'emision', 'expiracion']