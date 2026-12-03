from django.contrib import admin

from .models import Avaliacao, IndicadorMotor, Paciente, Profissional

admin.site.register([Profissional, Paciente, Avaliacao, IndicadorMotor])
