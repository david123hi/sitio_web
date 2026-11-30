from drf_spectacular.utils import OpenApiExample, extend_schema, extend_schema_view
from rest_framework import filters, viewsets

from api.permissions import PermisosPorRol, es_admin
from .models import ReservaDestino
from .serializers import ReservaDestinoPublicSerializer, ReservaDestinoSerializer

_EJ_RESERVA = {'viajero': 1, 'destino': 1, 'fecha_viaje': '2026-12-20', 'cantidad_personas': 2, 'estado': 'confirmada'}


@extend_schema_view(
    create=extend_schema(
        summary='Registrar una reserva (transacción)',
        description='El **total_clp se calcula en el servidor** (precio del destino × personas) dentro de una '
                    'transacción atómica con bloqueo del destino. Rechaza fechas pasadas y reservas duplicadas.',
        examples=[
            OpenApiExample('Solicitud', value=_EJ_RESERVA, request_only=True),
            OpenApiExample('Respuesta 201 (Administrador)', response_only=True, status_codes=['201'],
                           value={**_EJ_RESERVA, 'id': 3, 'viajero_nombre': 'Ana Pérez', 'destino_nombre': 'Torres del Paine',
                                  'total_clp': 2200000, 'creada': '2026-11-29T20:15:00Z'}),
            OpenApiExample('Reserva duplicada (400)', response_only=True, status_codes=['400'],
                           value={'error': {'codigo': 400, 'mensaje': 'Datos inválidos: revise el detalle.',
                                            'detalle': {'non_field_errors': ['Este viajero ya tiene una reserva a ese destino en esa fecha.']}}}),
        ]),
    update=extend_schema(summary='Modificar una reserva', examples=[OpenApiExample('Solicitud', value=_EJ_RESERVA, request_only=True)]),
    list=extend_schema(summary='Listar reservas (paginado, 20 por página)'),
    retrieve=extend_schema(summary='Consultar una reserva'),
    destroy=extend_schema(summary='Eliminar una reserva (requiere permiso de borrado)'),
)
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
