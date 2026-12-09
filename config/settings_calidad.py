"""Entorno MySQL aislado para pruebas y capturas con datos sintéticos."""
from .settings_local import *
DATABASES['default']['NAME'] = 'sgr_calidad_demo_20261209'
DATABASES['default']['TEST'] = {'NAME': 'test_sgr_calidad_20261209'}
ALLOWED_HOSTS = ['127.0.0.1', 'localhost', 'testserver']
MEDIA_ROOT = BASE_DIR / 'calidad_private_evidencias'
EMAIL_BACKEND = 'django.core.mail.backends.locmem.EmailBackend'
