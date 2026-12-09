"""Crea solo datos sintéticos en settings_demo, nunca en producción."""
import os, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
os.environ['DJANGO_SETTINGS_MODULE']='config.settings_demo'
import django
django.setup()
from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile
from django.utils import timezone
from catalogos.models import Cargo
from delegaciones.models import Delegacion
from funcionarios.models import Funcionario
from gestion.models import Actividad
U=get_user_model()
d,_=Delegacion.objects.get_or_create(nombre='Delegación DEMO A')
otra,_=Delegacion.objects.get_or_create(nombre='Delegación DEMO B')
cargo,_=Cargo.objects.get_or_create(nombre_cargo='Cargo ficticio')
for i,(nombre,rol,delegacion) in enumerate([('demo_admin','ADMIN',d),('demo_propietario','FUNC',d),('demo_ajeno','FUNC',otra)]):
    u,_=U.objects.get_or_create(username=nombre,defaults={'rol':rol})
    u.set_password('Demo.Pruebas.12345')
    u.save()
    f,_=Funcionario.objects.get_or_create(usuario=u,defaults={'delegacion':delegacion,'cargo':cargo,'rut':f'9900000{i}-0','nombre':nombre,'email':f'demo{i}@example.test'})
    if nombre=='demo_propietario':
        a,_=Actividad.objects.get_or_create(titulo='DEMOSTRACIÓN: respaldo privado',funcionario=f,defaults={'delegacion':d,'fecha_actividad':timezone.localdate(),'tipo_accion':Actividad.TipoAccion.EJECUTADA,'accion_realizada':'Prueba con datos sintéticos','creado_por':u})
        if not a.evidencia:
            a.evidencia.save('demo.pdf',ContentFile(b'%PDF-1.4\n% Datos ficticios para prueba de descarga\n%%EOF'))
        print('ACTIVIDAD_DEMO='+str(a.pk))
print('Datos sintéticos preparados exclusivamente en SQLite local.')
