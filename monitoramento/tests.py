from django.contrib.auth.models import User
from rest_framework.test import APITestCase

from .models import Avaliacao, Paciente, Profissional


class PermissoesTest(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user("admin", password="x", is_staff=True)
        self.u1 = User.objects.create_user("prof1", password="x")
        self.u2 = User.objects.create_user("prof2", password="x")
        self.up = User.objects.create_user("pac", password="x")
        self.p1 = Profissional.objects.create(usuario=self.u1, registro="1", especialidade="N")
        self.p2 = Profissional.objects.create(usuario=self.u2, registro="2", especialidade="N")
        self.pac1 = Paciente.objects.create(nome="A", data_nascimento="1950-01-01", profissional=self.p1, usuario=self.up)
        self.pac2 = Paciente.objects.create(nome="B", data_nascimento="1950-01-01", profissional=self.p2)
        self.av1 = Avaliacao.objects.create(paciente=self.pac1, data="2026-01-01")

    def test_anonimo_negado(self):
        self.assertIn(self.client.get("/api/v1/pacientes/").status_code, (401, 403))

    def test_profissional_ve_so_seus_pacientes(self):
        self.client.force_authenticate(self.u1)
        r = self.client.get("/api/v1/pacientes/")
        self.assertEqual([p["nome"] for p in r.data["results"]], ["A"])
        self.assertEqual(self.client.get(f"/api/v1/pacientes/{self.pac2.id}/").status_code, 404)

    def test_profissional_nao_exclui_nem_cria_para_outro(self):
        self.client.force_authenticate(self.u1)
        self.assertEqual(self.client.delete(f"/api/v1/pacientes/{self.pac1.id}/").status_code, 403)
        r = self.client.post("/api/v1/avaliacoes/", {"paciente": self.pac2.id, "data": "2026-02-01"})
        self.assertEqual(r.status_code, 403)
        r = self.client.post("/api/v1/avaliacoes/", {"paciente": self.pac1.id, "data": "2026-02-01"})
        self.assertEqual(r.status_code, 201)

    def test_paciente_somente_leitura_proprio(self):
        self.client.force_authenticate(self.up)
        self.assertEqual(len(self.client.get("/api/v1/avaliacoes/").data["results"]), 1)
        self.assertEqual(len(self.client.get("/api/v1/pacientes/").data["results"]), 1)
        r = self.client.post("/api/v1/avaliacoes/", {"paciente": self.pac1.id, "data": "2026-02-01"})
        self.assertEqual(r.status_code, 403)

    def test_admin_exclui(self):
        self.client.force_authenticate(self.admin)
        self.assertEqual(self.client.delete(f"/api/v1/pacientes/{self.pac2.id}/").status_code, 204)

    def test_pontuacao_invalida(self):
        self.client.force_authenticate(self.u1)
        r = self.client.post("/api/v1/indicadores/", {"avaliacao": self.av1.id, "tipo": "tremor", "pontuacao": 9})
        self.assertEqual(r.status_code, 400)

    def test_evolucao_e_filtros(self):
        from .models import IndicadorMotor
        av2 = Avaliacao.objects.create(paciente=self.pac1, data="2026-03-01")
        IndicadorMotor.objects.create(avaliacao=self.av1, tipo="tremor", pontuacao=3)
        IndicadorMotor.objects.create(avaliacao=av2, tipo="tremor", pontuacao=1)
        self.client.force_authenticate(self.u1)
        r = self.client.get(f"/api/v1/pacientes/{self.pac1.id}/evolucao/")
        self.assertEqual([x["pontuacao"] for x in r.data["evolucao"]["tremor"]], [3, 1])
        r = self.client.get("/api/v1/avaliacoes/?data__gte=2026-02-01")
        self.assertEqual(len(r.data["results"]), 1)
        r = self.client.get("/api/v1/indicadores/?tipo=rigidez")
        self.assertEqual(len(r.data["results"]), 0)

    def test_crud_paciente_pelo_profissional(self):
        self.client.force_authenticate(self.u1)
        r = self.client.post("/api/v1/pacientes/", {"nome": "C", "data_nascimento": "1960-05-05"})
        self.assertEqual(r.status_code, 201)
        pid = r.data["id"]
        self.assertEqual(self.client.patch(f"/api/v1/pacientes/{pid}/", {"estagio_hy": 3}).status_code, 200)
        self.assertEqual(self.client.get(f"/api/v1/pacientes/{pid}/").data["estagio_hy"], 3)
