from django.conf import settings
from django.db import models


class Profissional(models.Model):
    usuario = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    registro = models.CharField("registro profissional", max_length=30, unique=True)
    especialidade = models.CharField(max_length=80)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.usuario.get_full_name() or self.usuario.username} ({self.registro})"


class Paciente(models.Model):
    nome = models.CharField(max_length=120)
    data_nascimento = models.DateField()
    diagnostico = models.CharField(max_length=120, default="Doença de Parkinson")
    estagio_hy = models.PositiveSmallIntegerField("estágio Hoehn & Yahr", null=True, blank=True)
    profissional = models.ForeignKey(Profissional, on_delete=models.PROTECT, related_name="pacientes")
    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="paciente", help_text="Login do paciente (perfil somente leitura).",
    )
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["nome"]

    def __str__(self):
        return self.nome


class Avaliacao(models.Model):
    paciente = models.ForeignKey(Paciente, on_delete=models.CASCADE, related_name="avaliacoes")
    data = models.DateField()
    observacoes = models.TextField(blank=True)

    class Meta:
        ordering = ["-data"]

    def __str__(self):
        return f"{self.paciente} - {self.data}"


class IndicadorMotor(models.Model):
    class Tipo(models.TextChoices):
        TREMOR = "tremor", "Tremor de repouso"
        RIGIDEZ = "rigidez", "Rigidez"
        BRADICINESIA = "bradicinesia", "Bradicinesia"
        MARCHA = "marcha", "Marcha"
        EQUILIBRIO = "equilibrio", "Equilíbrio postural"

    avaliacao = models.ForeignKey(Avaliacao, on_delete=models.CASCADE, related_name="indicadores")
    tipo = models.CharField(max_length=20, choices=Tipo.choices)
    pontuacao = models.PositiveSmallIntegerField("pontuação (0-4)")

    class Meta:
        ordering = ["id"]

    def clean(self):
        from django.core.exceptions import ValidationError
        if self.pontuacao > 4:
            raise ValidationError({"pontuacao": "Pontuação deve estar entre 0 e 4."})

    def __str__(self):
        return f"{self.get_tipo_display()}: {self.pontuacao}"
