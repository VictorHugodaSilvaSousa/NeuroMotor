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
| Evolução | `/pacientes/{id}/evolucao/` (série das pontuações por tipo) |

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

## Variáveis de ambiente

| Variável | Uso | Padrão local |
|---|---|---|
| `SECRET_KEY` | Chave secreta do Django | chave de desenvolvimento |
| `DEBUG` | `True`/`False` | `True` |
| `ALLOWED_HOSTS` | Hosts separados por vírgula | `127.0.0.1,localhost` |
| `CSRF_TRUSTED_ORIGINS` | Origens HTTPS confiáveis | vazio |
| `DATABASE_URL` | Banco (PostgreSQL em produção) | SQLite local |
| `DJANGO_SUPERUSER_USERNAME` / `_PASSWORD` / `_EMAIL` | Cria o administrador no deploy | não definido |

## Implantação (Render)

O arquivo `render.yaml` descreve o Web Service e o PostgreSQL.
No Render: **New → Blueprint** → escolher este repositório. O build roda `build.sh`
(instala dependências, `collectstatic`, `migrate`) e o serviço inicia com `gunicorn neuromotor.wsgi`.
Defina as variáveis `DJANGO_SUPERUSER_*` no painel para criar o administrador.

**URL pública:** https://neuromotor.onrender.com (API em https://neuromotor.onrender.com/api/v1/)

## Autenticação

Sessão (Browsable API, `/api-auth/login/`) e HTTP Basic (Postman: aba Authorization → Basic Auth).
Sem autenticação, todos os endpoints respondem 403.
