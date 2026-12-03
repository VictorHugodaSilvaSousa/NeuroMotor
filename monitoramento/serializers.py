from rest_framework import serializers

from .models import Avaliacao, IndicadorMotor, Paciente, Profissional


class ProfissionalSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profissional
        fields = "__all__"


class PacienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Paciente
        fields = "__all__"
        extra_kwargs = {"profissional": {"required": False}}

    def validate(self, attrs):
        request = self.context.get("request")
        if request and request.user.is_staff and not attrs.get("profissional") and not self.instance:
            raise serializers.ValidationError({"profissional": "Obrigatório para administrador."})
        return attrs


class IndicadorMotorSerializer(serializers.ModelSerializer):
    class Meta:
        model = IndicadorMotor
        fields = "__all__"

    def validate_pontuacao(self, value):
        if not 0 <= value <= 4:
            raise serializers.ValidationError("Pontuação deve estar entre 0 e 4.")
        return value


class AvaliacaoSerializer(serializers.ModelSerializer):
    indicadores = IndicadorMotorSerializer(many=True, read_only=True)

    class Meta:
        model = Avaliacao
        fields = "__all__"
