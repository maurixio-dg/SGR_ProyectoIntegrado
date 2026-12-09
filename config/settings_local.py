"""Django local con MySQL de Wamp. No usar para despliegues públicos."""
import os
from pathlib import Path
_archivo = Path(__file__).resolve().parent.parent / '.env.wamp'
if not _archivo.is_file():
    raise RuntimeError('Falta .env.wamp con la conexión local a Wamp.')
for _linea in _archivo.read_text(encoding='utf-8').splitlines():
    if _linea.strip() and not _linea.lstrip().startswith('#'):
        _clave, _valor = _linea.split('=', 1)
        os.environ[_clave.strip()] = _valor.strip()
from .settings import *
DEBUG = True
ALLOWED_HOSTS = ['127.0.0.1', 'localhost']
SECURE_SSL_REDIRECT = False
SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False
SECURE_PROXY_SSL_HEADER = None
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

DATABASES['default']['OPTIONS'] = {'init_command': "SET sql_mode='STRICT_TRANS_TABLES,NO_ENGINE_SUBSTITUTION', default_storage_engine=InnoDB"}
