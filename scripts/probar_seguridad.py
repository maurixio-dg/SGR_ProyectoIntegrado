"""Ejecutar desde la raíz: python scripts/probar_seguridad.py"""
import os, sys, json, unittest
from pathlib import Path
from datetime import datetime, timezone
RAIZ=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(RAIZ))
os.environ['DJANGO_SETTINGS_MODULE']='config.settings_demo'
import django
django.setup()
from django.test.runner import DiscoverRunner
class Resultado(unittest.TextTestResult):
    def addSuccess(self,test):
        super().addSuccess(test)
        casos.append({'caso':test.id(),'descripcion':test.shortDescription(),'resultado':'OK'})
    def addFailure(self,test,err):
        super().addFailure(test,err)
        casos.append({'caso':test.id(),'descripcion':test.shortDescription(),'resultado':'FALLO'})
    def addError(self,test,err):
        super().addError(test,err)
        casos.append({'caso':test.id(),'descripcion':test.shortDescription(),'resultado':'ERROR'})
class Ejecutor(DiscoverRunner):
    def get_resultclass(self): return Resultado
casos=[]
fallos=Ejecutor(verbosity=2).run_tests(['usuarios.test_seguridad'])
destino=RAIZ/'evidencias_seguridad'
destino.mkdir(exist_ok=True)
(destino/'resultados.json').write_text(json.dumps({'fecha_utc':datetime.now(timezone.utc).isoformat(),'django':django.get_version(),'motor':'SQLite local, base temporal de pruebas','fallos':fallos,'casos':casos},indent=2,ensure_ascii=False),encoding='utf-8')
sys.exit(bool(fallos))
