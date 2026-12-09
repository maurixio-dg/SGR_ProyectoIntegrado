import os,sys
from pathlib import Path
from datetime import date
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
os.environ['DJANGO_SETTINGS_MODULE']='config.settings_calidad'
import django
django.setup()
from django.conf import settings
assert settings.DATABASES['default']['NAME']=='sgr_calidad_demo_20261209'
from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile
from gestion.models import Periodo
from matriz_sgr.models import CatalogoMatrizSGR,ItemMatrizSGR
from matriz_sgr.modelos_valoraciones import ValoracionCiudadanaSGR,AuditoriaValoracionCiudadanaSGR
U=get_user_model()
for nombre,rol in [('demo_supervisor','SUP'),('demo_auditor','AUD')]:
    u,nuevo=U.objects.get_or_create(username=nombre,defaults={'rol':rol,'first_name':rol+' de demostración'})
    if nuevo:u.set_password('Demo.Pruebas.12345');u.save()
a=U.objects.get(username='demo_admin');d=U.objects.get(username='demo_delegado')
periodo,_=Periodo.objects.get_or_create(nombre='Demostración calidad 2026',defaults={'fecha_inicio':date(2026,1,1),'fecha_fin':date(2026,12,31)})
cat,_=CatalogoMatrizSGR.objects.get_or_create(sha256='c'*64,defaults={'nombre_archivo':'catalogo_sintetico.xlsx','importado_por':a})
for fila,nombre in [(1,'FELICITACIONES'),(2,'RECONOCIMIENTOS')]:
    item,_=ItemMatrizSGR.objects.get_or_create(catalogo=cat,hoja='DEMO',fila=fila,defaults={'nombre':nombre,'ponderacion':10,'clase':'ESP','celda_item':'B'+str(fila)})
    if not ValoracionCiudadanaSGR.objects.filter(referencia='DEMO-CALIDAD-'+str(fila)).exists():
        v=ValoracionCiudadanaSGR(item=item,delegacion=d.funcionario.delegacion,periodo=periodo,fecha_documento=date(2026,12,8),referencia='DEMO-CALIDAD-'+str(fila),remitente='Vecino ficticio',medio='DELEG',descripcion='Documento ficticio destinado a demostrar la revisión autorizada.',informado_por=d)
        v.respaldo.save('documento_ficticio.pdf',ContentFile(b'%PDF-1.4\nDocumento ficticio\n%%EOF'),save=False)
        v.full_clean();v.save()
        AuditoriaValoracionCiudadanaSGR.objects.create(valoracion=v,usuario=d,accion='INGRESO',detalle='Demostración sintética pendiente de revisión.')
print('Perfiles y dos documentos sintéticos preparados.')
