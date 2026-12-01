from rest_framework import serializers
from .models import Restaurante, TipoCocina


class TipoCocinaSerializer(serializers.ModelSerializer):
    class Meta:
        model = TipoCocina
        fields = ['id', 'nombre']
        read_only_fields = ['id']


class RestauranteSerializer(serializers.ModelSerializer):
    tipo_cocina_nombre = serializers.CharField(source='tipo_cocina.nombre', read_only=True)

    class Meta:
        model = Restaurante
        fields = ['id', 'slug', 'nombre', 'tipo_cocina', 'tipo_cocina_nombre', 'ciudad', 'direccion',
                  'rango_precio', 'calificacion', 'descripcion', 'imagen']
        read_only_fields = ['id']

    def validate_calificacion(self, v):
        if not 0 <= v <= 5:
            raise serializers.ValidationError('La calificación debe estar entre 0 y 5.')
        return v


class RestaurantePublicSerializer(RestauranteSerializer):
    """Perfiles no Administrador: sin la dirección exacta."""
    class Meta(RestauranteSerializer.Meta):
        fields = [f for f in RestauranteSerializer.Meta.fields if f != 'direccion']
