"""Reparación explícita de la copia local respaldada; no altera otras bases."""
import os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
os.environ['DJANGO_SETTINGS_MODULE']='config.settings_local'
import django
django.setup()
from django.db import connection
from django.apps import apps
assert connection.settings_dict['NAME']=='sgr_local_20261209'
with connection.cursor() as c:
    c.execute('SELECT TABLE_NAME FROM information_schema.TABLES WHERE TABLE_SCHEMA=%s AND ENGINE<>%s',[connection.settings_dict['NAME'],'InnoDB'])
    tablas=[r[0] for r in c.fetchall()]
    for tabla in tablas:
        c.execute('ALTER TABLE '+connection.ops.quote_name(tabla)+' ENGINE=InnoDB')
print('Tablas convertidas:',len(tablas))
creadas=0
with connection.schema_editor() as editor:
    for modelo in apps.get_models(include_auto_created=True):
        with connection.cursor() as c:
            restricciones=connection.introspection.get_constraints(c,modelo._meta.db_table)
        existentes={tuple(v['columns']) for v in restricciones.values() if v.get('foreign_key')}
        for campo in modelo._meta.local_fields:
            if campo.remote_field and campo.db_constraint and (campo.column,) not in existentes:
                editor.execute(editor._create_fk_sql(modelo,campo,'_fk_%(to_table)s_%(to_column)s'))
                creadas+=1
print('Relaciones FK añadidas:',creadas)
