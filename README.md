# NeuroMotor

API REST para acompanhamento de sinais motores em pacientes com doença de Parkinson.
Projeto Final de Programação para Web II (Python, Django e Django REST Framework).

**Autor:** Victor Hugo da Silva Sousa

> Todos os dados utilizados são fictícios.

## Funcionalidades

- Cadastro de profissionais, pacientes, avaliações e indicadores motores (CRUD).
- Indicadores por avaliação: tremor, rigidez, bradicinesia, marcha e equilíbrio (pontuação de 0 a 4).
- Filtros: pacientes por profissional/estágio; avaliações por paciente e período; indicadores por tipo.
- Autenticação obrigatória e permissões por perfil:

| Perfil | Acesso |
|---|---|
| Administrador (`is_staff`) | Tudo, inclusive exclusão |
| Profissional | CRUD (sem DELETE) apenas dos próprios pacientes, avaliações e indicadores |
| Paciente | Somente leitura dos próprios dados |

## Modelo de dados

`Profissional 1—N Paciente 1—N Avaliacao 1—N IndicadorMotor`

## Endpoints (`/api/v1/`)

| Recurso | Rotas |
|---|---|
| Profissionais | `/profissionais/`, `/profissionais/{id}/` |
| Pacientes | `/pacientes/`, `/pacientes/{id}/` |
| Avaliações | `/avaliacoes/?paciente=1&data__gte=2026-01-01` |
| Indicadores | `/indicadores/?tipo=tremor` |

Login da Browsable API: `/api-auth/login/`. Painel administrativo: `/admin/`.

## Como executar

```bash
python -m venv venv
venv\Scripts\activate        # Linux/Mac: source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Testes: `python manage.py test`

## Implantação

Planejada para o Render (Web Service + PostgreSQL), com `SECRET_KEY`, `DEBUG`,
`ALLOWED_HOSTS` e `DATABASE_URL` em variáveis de ambiente.
