from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("profissionais", views.ProfissionalViewSet)
router.register("pacientes", views.PacienteViewSet)
router.register("avaliacoes", views.AvaliacaoViewSet)
router.register("indicadores", views.IndicadorMotorViewSet)

urlpatterns = router.urls
