from rest_framework import serializers
from .models import Articulo, Categoria


class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = ['id', 'nombre']
        read_only_fields = ['id']


class ArticuloSerializer(serializers.ModelSerializer):
    categoria_nombre = serializers.CharField(source='categoria.nombre', read_only=True)
    tiempo_lectura = serializers.IntegerField(read_only=True)

    class Meta:
        model = Articulo
        fields = ['id', 'titulo', 'categoria', 'categoria_nombre', 'autor', 'fecha',
                  'resumen', 'contenido', 'imagen', 'tiempo_lectura']
        read_only_fields = ['id']

    def validate_titulo(self, v):
        v = v.strip()
        if len(v) < 5:
            raise serializers.ValidationError('El título debe tener al menos 5 caracteres.')
        return v


class ArticuloPublicSerializer(ArticuloSerializer):
    """Perfiles no Administrador: se omite el contenido completo (solo resumen)."""
    class Meta(ArticuloSerializer.Meta):
        fields = [f for f in ArticuloSerializer.Meta.fields if f != 'contenido']
