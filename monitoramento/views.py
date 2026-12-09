from django.db.models import Q
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied, ValidationError

from .models import Avaliacao, IndicadorMotor, Paciente, Profissional
from .permissions import PerfilPermission, eh_admin, paciente_de, profissional_de
from .serializers import (AvaliacaoSerializer, IndicadorMotorSerializer,
                          PacienteSerializer, ProfissionalSerializer)


def filtrar_por_perfil(qs, user, campo_paciente):
    """Limita o queryset ao que o usuário pode ver. campo_paciente: caminho até Paciente."""
    if eh_admin(user):
        return qs
    prof = profissional_de(user)
    if prof:
        return qs.filter(**{f"{campo_paciente}__profissional": prof})
    pac = paciente_de(user)
    if pac:
        return qs.filter(**{campo_paciente: pac})
    return qs.none()


def exigir_paciente_proprio(user, paciente):
    prof = profissional_de(user)
    if not eh_admin(user) and (prof is None or paciente.profissional_id != prof.id):
        raise PermissionDenied("Paciente não pertence a este profissional.")


class ProfissionalViewSet(viewsets.ModelViewSet):
    queryset = Profissional.objects.all()
    serializer_class = ProfissionalSerializer
    permission_classes = [PerfilPermission]

    def get_queryset(self):
        user = self.request.user
        if eh_admin(user):
            return self.queryset
        prof = profissional_de(user)
        return self.queryset.filter(pk=prof.pk) if prof else self.queryset.none()


class PacienteViewSet(viewsets.ModelViewSet):
    queryset = Paciente.objects.all()
    serializer_class = PacienteSerializer
    permission_classes = [PerfilPermission]
    filterset_fields = ["profissional", "estagio_hy"]

    def get_queryset(self):
        user = self.request.user
        if eh_admin(user):
            return self.queryset
        prof = profissional_de(user)
        if prof:
            return self.queryset.filter(profissional=prof)
        pac = paciente_de(user)
        return self.queryset.filter(pk=pac.pk) if pac else self.queryset.none()

    @action(detail=True, methods=["get"])
    def evolucao(self, request, pk=None):
        """Série histórica das pontuações do paciente, agrupada por tipo de indicador."""
        paciente = self.get_object()
        indicadores = (IndicadorMotor.objects.filter(avaliacao__paciente=paciente)
                       .select_related("avaliacao").order_by("avaliacao__data"))
        serie = {}
        for ind in indicadores:
            serie.setdefault(ind.tipo, []).append(
                {"data": ind.avaliacao.data, "pontuacao": ind.pontuacao})
        return Response({"paciente": paciente.id, "nome": paciente.nome, "evolucao": serie})

    def perform_create(self, serializer):
        if eh_admin(self.request.user):
            serializer.save()
        else:
            serializer.save(profissional=profissional_de(self.request.user))

    def perform_update(self, serializer):
        if eh_admin(self.request.user):
            serializer.save()
        else:
            serializer.save(profissional=profissional_de(self.request.user))


class AvaliacaoViewSet(viewsets.ModelViewSet):
    queryset = Avaliacao.objects.prefetch_related("indicadores")
    serializer_class = AvaliacaoSerializer
    permission_classes = [PerfilPermission]
    filterset_fields = {"paciente": ["exact"], "data": ["gte", "lte"]}

    def get_queryset(self):
        return filtrar_por_perfil(self.queryset, self.request.user, "paciente")

    def perform_create(self, serializer):
        exigir_paciente_proprio(self.request.user, serializer.validated_data["paciente"])
        serializer.save()

    def perform_update(self, serializer):
        paciente = serializer.validated_data.get("paciente", serializer.instance.paciente)
        exigir_paciente_proprio(self.request.user, paciente)
        serializer.save()


class IndicadorMotorViewSet(viewsets.ModelViewSet):
    queryset = IndicadorMotor.objects.select_related("avaliacao__paciente")
    serializer_class = IndicadorMotorSerializer
    permission_classes = [PerfilPermission]
    filterset_fields = ["avaliacao", "tipo"]

    def get_queryset(self):
        return filtrar_por_perfil(self.queryset, self.request.user, "avaliacao__paciente")

    def perform_create(self, serializer):
        exigir_paciente_proprio(self.request.user, serializer.validated_data["avaliacao"].paciente)
        serializer.save()

    def perform_update(self, serializer):
        avaliacao = serializer.validated_data.get("avaliacao", serializer.instance.avaliacao)
        exigir_paciente_proprio(self.request.user, avaliacao.paciente)
        serializer.save()
