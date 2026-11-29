from django.db import transaction
from django.utils import timezone
from rest_framework import serializers

from destinos.models import Destino
from .models import ReservaDestino


class ReservaDestinoSerializer(serializers.ModelSerializer):
    """Transacción: reserva de un destino para un viajero. El total se calcula en el servidor."""
    viajero_nombre = serializers.CharField(source='viajero.nombre', read_only=True)
    destino_nombre = serializers.CharField(source='destino.nombre', read_only=True)

    class Meta:
        model = ReservaDestino
        fields = ['id', 'viajero', 'viajero_nombre', 'destino', 'destino_nombre',
                  'fecha_viaje', 'cantidad_personas', 'total_clp', 'estado', 'creada']
        read_only_fields = ['id', 'total_clp', 'creada']

    def validate_fecha_viaje(self, v):
        if v < timezone.localdate():
            raise serializers.ValidationError('La fecha del viaje no puede estar en el pasado.')
        return v

    def _duplicada(self, viajero, destino, fecha):
        qs = ReservaDestino.objects.filter(viajero=viajero, destino=destino,
                                           fecha_viaje=fecha, estado='confirmada')
        if self.instance is not None:
            qs = qs.exclude(pk=self.instance.pk)
        return qs.exists()

    def _guardar(self, instance, data):
        with transaction.atomic():
            dest = Destino.objects.select_for_update().get(pk=data['destino'].pk)  # bloquea el destino
            viajero = data.get('viajero', getattr(instance, 'viajero', None))
            fecha = data.get('fecha_viaje', getattr(instance, 'fecha_viaje', None))
            cant = data.get('cantidad_personas', getattr(instance, 'cantidad_personas', 1))
            estado = data.get('estado', getattr(instance, 'estado', 'confirmada'))
            if estado == 'confirmada' and self._duplicada(viajero, dest, fecha):
                raise serializers.ValidationError(
                    {'non_field_errors': ['Este viajero ya tiene una reserva a ese destino en esa fecha.']})
            data['total_clp'] = dest.precio_clp * cant
            if instance is None:
                return ReservaDestino.objects.create(**data)
            for k, v in data.items():
                setattr(instance, k, v)
            instance.save()
            return instance

    def create(self, validated_data):
        validated_data.setdefault('estado', 'confirmada')
        return self._guardar(None, validated_data)

    def update(self, instance, validated_data):
        validated_data.setdefault('destino', instance.destino)
        return self._guardar(instance, validated_data)


class ReservaDestinoPublicSerializer(ReservaDestinoSerializer):
    """Perfiles no Administrador: sin datos financieros (total)."""
    class Meta(ReservaDestinoSerializer.Meta):
        fields = [f for f in ReservaDestinoSerializer.Meta.fields if f != 'total_clp']
