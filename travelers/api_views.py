from django.db import transaction
from django.db.models import Count, Q
from rest_framework import filters, viewsets

from cuentas.roles import ADMINISTRADOR, rol_de

from .models import Participacion, Viaje, Viajero
from api.permissions import PermisosPorRol
from .serializers import (
    ParticipacionSerializer, ViajeroPublicSerializer, ViajeroSerializer, ViajeSerializer,
)

class ViajeroViewSet(viewsets.ModelViewSet):
    """Mantenedor de viajeros. El correo solo lo ve el perfil Administrador."""
    queryset = Viajero.objects.all()
    permission_classes = [PermisosPorRol]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    # Se excluye `correo` de búsqueda y orden a propósito: si no, un perfil sin
    # acceso al correo podría deducirlo probando búsquedas.
    search_fields = ['nombre']
    ordering_fields = ['id', 'nombre']

    def get_serializer_class(self):
        # Al generar la documentación Swagger se describe la versión completa.
        if getattr(self, 'swagger_fake_view', False) or rol_de(self.request.user) == ADMINISTRADOR:
            return ViajeroSerializer
        return ViajeroPublicSerializer

    def perform_destroy(self, instance):
        """Al borrar un viajero se borran sus participaciones: se actualiza el estado de sus viajes."""
        with transaction.atomic():
            ids = list(instance.participaciones.values_list('viaje_id', flat=True))
            viajes = list(Viaje.objects.select_for_update().filter(pk__in=ids))
            instance.delete()
            for viaje in viajes:
                viaje.sincronizar_estado()

class ViajeViewSet(viewsets.ReadOnlyModelViewSet):
    """Viajes con sus cupos (solo lectura): contexto de la transacción de inscripción."""
    permission_classes = [PermisosPorRol]
    serializer_class = ViajeSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['actividad', 'destino__nombre']
    ordering_fields = ['id', 'inicio', 'fin', 'estado']

    def get_queryset(self):
        return (Viaje.objects
                .select_related('destino')
                .annotate(confirmados=Count('participaciones', filter=Q(participaciones__estado='C')))
                .order_by('inicio', 'fin', 'id'))


class ParticipacionViewSet(viewsets.ModelViewSet):
    """
    Transacción de inscripción de participantes.
    Filtros opcionales: ?viaje=<id>, ?viajero=<id>, ?estado=<C|P|N>
    """
    queryset = Participacion.objects.select_related('viaje', 'viajero')
    serializer_class = ParticipacionSerializer
    permission_classes = [PermisosPorRol]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['viajero__nombre', 'viaje__actividad']
    ordering_fields = ['id', 'viaje', 'viajero']

    def get_queryset(self):
        qs = super().get_queryset()
        for campo in ('viaje', 'viajero'):
            valor = self.request.query_params.get(campo)
            if valor and valor.isdigit():
                qs = qs.filter(**{f'{campo}_id': int(valor)})
        estado = self.request.query_params.get('estado')
        if estado:
            qs = qs.filter(estado=estado)
        return qs

    def perform_destroy(self, instance):
        """Al eliminar una participación se libera el cupo y se sincroniza el viaje."""
        with transaction.atomic():
            viaje = Viaje.objects.select_for_update().get(pk=instance.viaje_id)
            instance.delete()
            viaje.sincronizar_estado()