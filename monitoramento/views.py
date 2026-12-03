from rest_framework import viewsets

from .models import Avaliacao, IndicadorMotor, Paciente, Profissional
from .serializers import (AvaliacaoSerializer, IndicadorMotorSerializer,
                          PacienteSerializer, ProfissionalSerializer)


class ProfissionalViewSet(viewsets.ModelViewSet):
    queryset = Profissional.objects.all()
    serializer_class = ProfissionalSerializer


class PacienteViewSet(viewsets.ModelViewSet):
    queryset = Paciente.objects.all()
    serializer_class = PacienteSerializer
    filterset_fields = ["profissional", "estagio_hy"]


class AvaliacaoViewSet(viewsets.ModelViewSet):
    queryset = Avaliacao.objects.prefetch_related("indicadores")
    serializer_class = AvaliacaoSerializer
    filterset_fields = {"paciente": ["exact"], "data": ["gte", "lte"]}


class IndicadorMotorViewSet(viewsets.ModelViewSet):
    queryset = IndicadorMotor.objects.all()
    serializer_class = IndicadorMotorSerializer
    filterset_fields = ["avaliacao", "tipo"]
