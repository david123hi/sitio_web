from rest_framework import serializers
from .models import Area, Curso


class AreaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Area
        fields = ['id', 'nombre']
        read_only_fields = ['id']


class CursoSerializer(serializers.ModelSerializer):
    area_nombre = serializers.CharField(source='area.nombre', read_only=True)
    es_gratuito = serializers.BooleanField(read_only=True)

    class Meta:
        model = Curso
        fields = ['id', 'titulo', 'area', 'area_nombre', 'instructor', 'nivel', 'duracion_horas',
                  'precio_clp', 'es_gratuito', 'descripcion', 'imagen']
        read_only_fields = ['id']

    def validate_duracion_horas(self, v):
        if v <= 0:
            raise serializers.ValidationError('La duración debe ser de al menos 1 hora.')
        return v


class CursoPublicSerializer(CursoSerializer):
    """Perfiles no Administrador: sin el precio (dato financiero)."""
    class Meta(CursoSerializer.Meta):
        fields = [f for f in CursoSerializer.Meta.fields if f not in ('precio_clp', 'es_gratuito')]
