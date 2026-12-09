import os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
os.environ['DJANGO_SETTINGS_MODULE']='config.settings_calidad'
import django
django.setup()
from usuarios.test_seguridad import SeguridadTests
from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile
if get_user_model().objects.exists():
    raise RuntimeError('La base de demostración ya contiene usuarios; no se reemplazan.')
class Datos: pass
SeguridadTests.setUpTestData.__func__(Datos)
Datos.actividad.evidencia.save('calidad_demo.pdf',ContentFile(b'%PDF-1.4\n% Evidencia sintetica para comprobar descarga\n%%EOF'))
print('Demostración MySQL preparada. Actividad:',Datos.actividad.pk)
