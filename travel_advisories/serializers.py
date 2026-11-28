from rest_framework import serializers
from destinos.models import Destino
from .models import Alerta, RequisitoVacuna

class RequisitoVacunaSerializer(serializers.ModelSerializer):
    vacuna_nombre = serializers.CharField(source ='vacuna.nombre', read_only=True)

    class Meta:
        model = RequisitoVacuna
        fields = ['id', 'vacuna_nombre', 'pais', 'tipo', 'notas']
        read_only_fields = fields

class AlertaSerializer(serializers.ModelSerializer):
    destino = serializers.PrimaryKeyRelatedField(source = 'pais', queryset=Destino.objects.all())
    destino_nombre = serializers.CharField(source='pais.nombre', read_only=True)
    requisitos_vacunas = RequisitoVacunaSerializer(many=True, read_only=True)

    class Meta:
        model = Alerta
        fields = ['id', 'titulo', 'destino', 'destino_nombre', 'nivel', 'emision', 'expiracion', 'descripcion', 'activo', 'requisitos_vacunas']
        read_only_fields = ['id']

    def validate_titulo(self, value):
        value = value.strip()
        if len(value) < 3:
            raise serializers.ValidationError("El título debe contener más de tres caracteres.")
        return value

    def validate_description(self, value):
        value = value.strip()
        if len(value) < 5:
            raise serializers.ValidationError("La descripción debe contener más de cinco caracteres.")
        return value

    def validate(self, attrs):
        emision = attrs.get('emision', getattr(self.instance, 'emision', None))
        expiracion = attrs.get('expiracion', getattr(self.instance, 'expiracion', None))
        if emision and expiracion and expiracion < emision:
            raise serializers.ValidationError("La fecha de expiración no puede ser anterior a la fecha de emisión.")
        return attrs