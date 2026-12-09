"""Inicia el SGR local conectado a la base MySQL de Wamp."""
import os
import sys
from pathlib import Path
RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
os.chdir(RAIZ)
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings_local'
from django.core.management import execute_from_command_line
execute_from_command_line(['manage.py', 'runserver', '127.0.0.1:8001', '--noreload'])
