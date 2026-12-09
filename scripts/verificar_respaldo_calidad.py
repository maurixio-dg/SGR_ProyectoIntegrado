import os,sys,json,hashlib,time,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
os.environ['DJANGO_SETTINGS_MODULE']='config.settings_calidad'
import django
django.setup()
from django.db import connection
from django.conf import settings
import MySQLdb
R=Path(settings.BASE_DIR);D=R/'evidencias_calidad'
fuente='sgr_calidad_demo_20261209';destino='sgr_calidad_restore_20261209'
assert connection.settings_dict['NAME']==fuente
backup=Path('C:/workspace/SGR_respaldo/calidad_sintetica.sql')
inicio=time.perf_counter()
with backup.open('wb') as f:
    subprocess.run(['C:/wamp64/bin/mysql/mysql8.4.7/bin/mysqldump.exe','--host=127.0.0.1','--user=root','--single-transaction','--skip-lock-tables','--no-tablespaces',fuente],stdout=f,check=True)
with backup.open('rb') as f:
    subprocess.run(['C:/wamp64/bin/mysql/mysql8.4.7/bin/mysql.exe','--host=127.0.0.1','--user=root',destino],stdin=f,check=True)
segundos=round(time.perf_counter()-inicio,3)
def huellas(nombre):
    db=MySQLdb.connect(host='127.0.0.1',user='root',database=nombre,charset='utf8mb4')
    c=db.cursor();c.execute('SHOW TABLES');tablas=[r[0] for r in c.fetchall()];salida={}
    for tabla in tablas:
        assert tabla.replace('_','').isalnum()
        c.execute('SELECT * FROM '+chr(96)+tabla+chr(96))
        filas=sorted(json.dumps(list(f),default=str,ensure_ascii=False) for f in c.fetchall())
        salida[tabla]=hashlib.sha256(('\n'.join(filas)).encode()).hexdigest()
    db.close();return salida
original=huellas(fuente);restaurada=huellas(destino)
assert original==restaurada
with connection.cursor() as c:
    c.execute('SELECT ENGINE,COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=%s GROUP BY ENGINE',[fuente]);motores=dict(c.fetchall())
    c.execute('SELECT COUNT(*) FROM information_schema.REFERENTIAL_CONSTRAINTS WHERE CONSTRAINT_SCHEMA=%s',[fuente]);relaciones=c.fetchone()[0]
resultado={'restauracion':'OK','tablas_comparadas':len(original),'contenido_identico':original==restaurada,'segundos_dump_y_restore':segundos,'alcance':'Respaldo SQL sintético local; no incluye archivos adjuntos ni prueba recuperación AWS','motores':motores,'relaciones_fk':relaciones}
(D/'restauracion.json').write_text(json.dumps(resultado,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(resultado,ensure_ascii=False))
