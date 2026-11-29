from rest_framework import filters, viewsets

from api.permissions import PermisosPorRol, es_admin
from .models import ReservaDestino
from .serializers import ReservaDestinoPublicSerializer, ReservaDestinoSerializer


class ReservaDestinoViewSet(viewsets.ModelViewSet):
    """Transacción de reserva de destinos. Filtros: ?destino=<id>, ?viajero=<id>, ?estado=confirmada|cancelada"""
    queryset = ReservaDestino.objects.select_related('viajero', 'destino')
    permission_classes = [PermisosPorRol]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['viajero__nombre', 'destino__nombre']
    ordering_fields = ['id', 'fecha_viaje', 'creada']

    def get_serializer_class(self):
        if getattr(self, 'swagger_fake_view', False) or es_admin(self.request):
            return ReservaDestinoSerializer
        return ReservaDestinoPublicSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        for campo in ('destino', 'viajero'):
            v = self.request.query_params.get(campo)
            if v and v.isdigit():
                qs = qs.filter(**{f'{campo}_id': int(v)})
        est = self.request.query_params.get('estado')
        return qs.filter(estado=est) if est else qs
