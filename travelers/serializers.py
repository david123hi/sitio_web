from django.db import transaction
from rest_framework import serializers
from .models import Viajero, Participacion, Viaje

class ViajeroSerializer(serializers.ModelSerializer):
    class Meta:
        model = Viajero
        fields = ['id', 'nombre', 'correo']
        read_only_fields = ['id']
    def validate_nombre(self, value):
        value = value.strip()
        if len(value) < 3:
            raise serializers.ValidationError("El nombre debe contener más de tres caracteres.")
        return value
    def validate_correo(self, value):
        value = value.strip().lower()
        existentes = Viajero.objects.filter(correo__iexact=value)
        if self.instance is not None:
            existentes = existentes.exclude(pk=self.instance.pk)
        if existentes.exists():
            raise serializers.ValidationError("Ya existe un viajero con este correo.")
        return value

class ViajeroPublicSerializer(ViajeroSerializer):
    """Versión para perfiles no Administrador: el correo (dato privado) nunca se muestra.
    Se puede enviar al crear/modificar, pero no aparece en las respuestas."""
    class Meta(ViajeroSerializer.Meta):
        extra_kwargs = {'correo': {'write_only': True}}

class ViajeSerializer(serializers.ModelSerializer):
    """Viaje (solo lectura) con sus cupos. `confirmados` viene anotado desde la vista."""
    destino_nombre = serializers.CharField(source='destino.nombre', read_only=True)
    confirmados = serializers.IntegerField(read_only=True)
    cupos_disponibles = serializers.SerializerMethodField()

    class Meta:
        model = Viaje
        fields = ['id', 'actividad', 'destino', 'destino_nombre', 'inicio', 'fin',
                  'cupos', 'confirmados', 'cupos_disponibles', 'estado']
        read_only_fields = fields

    def get_cupos_disponibles(self, obj) -> int:
        return obj.cupos - obj.confirmados


class ParticipacionSerializer(serializers.ModelSerializer):
    viaje_actividad = serializers.CharField(source='viaje.actividad', read_only=True)
    viajero_nombre = serializers.CharField(source='viajero.nombre', read_only=True)

    class Meta:
        model = Participacion
        fields = ['id', 'viaje', 'viaje_actividad', 'viajero', 'viajero_nombre', 'rol', 'estado']
        read_only_fields = ['id']

    @staticmethod
    def _errores_de_negocio(viaje, instance, data):
        """Devuelve {campo: mensaje} con las reglas incumplidas ({} si todo está bien)."""
        viajero = data.get('viajero', getattr(instance, 'viajero', None))
        rol = data.get('rol', getattr(instance, 'rol', 'V'))
        estado = data.get('estado', getattr(instance, 'estado', 'P'))
        otras = viaje.participaciones.all()
        if instance is not None:
            otras = otras.exclude(pk=instance.pk)

        errores = {}
        if viaje.estado == 'F':
            errores['viaje'] = 'El viaje está finalizado: no admite cambios en sus participantes.'
        if viajero is not None and otras.filter(viajero=viajero).exists():
            errores['viajero'] = 'Este viajero ya participa en el viaje.'
        if rol == 'O' and otras.filter(rol='O').exists():
            errores['rol'] = 'El viaje ya tiene un organizador.'
        if estado == 'C' and otras.filter(estado='C').count() >= viaje.cupos:
            errores['estado'] = 'No quedan cupos disponibles para confirmar esta participación.'
        return errores

    def validate(self, attrs):
        # Primera validación (sin bloqueo) para dar errores claros por campo.
        if self.instance is not None and 'viaje' in attrs and attrs['viaje'].pk != self.instance.viaje_id:
            raise serializers.ValidationError(
                {'viaje': 'No se puede cambiar el viaje de una participación: elimínela e inscriba de nuevo.'}
            )
        viaje = attrs.get('viaje') or self.instance.viaje
        errores = self._errores_de_negocio(viaje, self.instance, attrs)
        if errores:
            raise serializers.ValidationError(errores)
        return attrs

    def create(self, validated_data):
        return self._guardar(None, validated_data)

    def update(self, instance, validated_data):
        return self._guardar(instance, validated_data)

    def _guardar(self, instance, data):
        viaje_id = instance.viaje_id if instance is not None else data['viaje'].pk
        with transaction.atomic():
            viaje = Viaje.objects.select_for_update().get(pk=viaje_id)
            errores = self._errores_de_negocio(viaje, instance, data)  # revalida con el viaje bloqueado
            if errores:
                raise serializers.ValidationError(errores)
            if instance is None:
                instance = Participacion.objects.create(**{**data, 'viaje': viaje})
            else:
                for campo, valor in data.items():
                    if campo != 'viaje':
                        setattr(instance, campo, valor)
                instance.save()
            viaje.sincronizar_estado()
        return instance