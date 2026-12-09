import os,sys,json,unittest
from pathlib import Path
from datetime import datetime,timezone
R=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(R))
os.environ['DJANGO_SETTINGS_MODULE']='config.settings_calidad'
import django
django.setup()
from django.test.runner import DiscoverRunner
casos=[]
class Resultado(unittest.TextTestResult):
    def guardar(self,test,resultado):
        if test.id().startswith(('calidad.','usuarios.test_seguridad.','matriz_sgr.test_valoraciones.')):
            texto=test.shortDescription() or test.id()
            casos.append({'dimension':texto.split(':')[0] if ':' in texto else 'Seguridad','descripcion':texto,'resultado':resultado})
    def addSuccess(self,test): super().addSuccess(test);self.guardar(test,'OK')
    def addFailure(self,test,err): super().addFailure(test,err);self.guardar(test,'FALLO')
    def addError(self,test,err): super().addError(test,err);self.guardar(test,'ERROR')
class Ejecutor(DiscoverRunner):
    def get_resultclass(self): return Resultado
    def run_suite(self,suite,**kwargs):
        resultado=super().run_suite(suite,**kwargs)
        self.resultado=resultado
        return resultado
runner=Ejecutor(verbosity=2,interactive=False)
fallos=runner.run_tests([])
r=runner.resultado
D=R/'evidencias_calidad';D.mkdir(exist_ok=True)
(D/'calidad_resultados.json').write_text(json.dumps({'fecha':datetime.now(timezone.utc).isoformat(),'entorno':'MySQL 8.4.7 de Wamp; base temporal test_sgr_calidad_20261209; datos sintéticos','total':r.testsRun,'aprobadas':r.testsRun-len(r.errors)-len(r.failures)-len(r.skipped),'fallos':fallos,'casos':casos},ensure_ascii=False,indent=2),encoding='utf-8')
sys.exit(bool(fallos))
