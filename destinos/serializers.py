from rest_framework import serializers
from .models import Continente, Destino


class ContinenteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Continente
        fields = ['id', 'nombre']
        read_only_fields = ['id']


class DestinoSerializer(serializers.ModelSerializer):
    continente_nombre = serializers.CharField(source='continente.nombre', read_only=True)
    categoria_precio = serializers.CharField(read_only=True)

    class Meta:
        model = Destino
        fields = ['id', 'slug', 'nombre', 'pais', 'continente', 'continente_nombre',
                  'precio_clp', 'categoria_precio', 'duracion_dias', 'descripcion', 'imagen']
        read_only_fields = ['id']

    def validate_precio_clp(self, v):
        if v <= 0:
            raise serializers.ValidationError('El precio debe ser mayor que 0.')
        return v

    def validate_duracion_dias(self, v):
        if v <= 0:
            raise serializers.ValidationError('La duración debe ser al menos 1 día.')
        return v


class DestinoPublicSerializer(DestinoSerializer):
    """Perfiles no Administrador: no ven el precio de referencia (dato financiero interno)."""
    class Meta(DestinoSerializer.Meta):
        fields = [f for f in DestinoSerializer.Meta.fields if f not in ('precio_clp', 'categoria_precio')]
