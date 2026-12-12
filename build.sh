#!/usr/bin/env bash
set -o errexit
pip install -r requirements.txt
python manage.py collectstatic --noinput
python manage.py migrate
if [ -n "$DJANGO_SUPERUSER_USERNAME" ] && [ -n "$DJANGO_SUPERUSER_PASSWORD" ]; then
  python manage.py shell -c "
import os
from django.contrib.auth import get_user_model
U = get_user_model()
u, criado = U.objects.get_or_create(username=os.environ['DJANGO_SUPERUSER_USERNAME'],
                                    defaults={'email': os.environ.get('DJANGO_SUPERUSER_EMAIL', '')})
u.is_staff = u.is_superuser = u.is_active = True
u.set_password(os.environ['DJANGO_SUPERUSER_PASSWORD'])
u.save()
print('Administrador', u.username, 'criado' if criado else 'atualizado')
"
fi
