"""Solo pruebas locales; nunca usar este módulo para publicar el sistema."""
import os
os.environ.setdefault('DJANGO_SECRET_KEY', 'solo-demostracion-local-no-usar-en-produccion-2026')
from .settings import *
DEBUG = True
ALLOWED_HOSTS = ['127.0.0.1', 'localhost', 'testserver']
DATABASES = {'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': BASE_DIR / 'demo_security.sqlite3'}}
SECURE_SSL_REDIRECT = False
SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False
EMAIL_BACKEND = 'django.core.mail.backends.locmem.EmailBackend'
MEDIA_ROOT = BASE_DIR / 'demo_private_evidencias'
