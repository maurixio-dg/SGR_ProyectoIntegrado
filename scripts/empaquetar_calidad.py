from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import json,html,shutil
R=Path(__file__).resolve().parent.parent;D=Path('C:/workspace/SGR_entrega_calidad');E=R/'evidencias_calidad'
reg=json.loads((E/'capturas.json').read_text(encoding='utf-8'))
galeria='<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>SGR · Evidencias de calidad</title><style>body{font:17px system-ui;max-width:1500px;margin:auto;padding:25px;background:#edf2f0;color:#173e32}article{background:white;padding:24px;margin:25px 0;border-radius:12px}img{max-width:100%;height:auto;border:1px solid #ccd}a{color:#145f5a}nav{line-height:2}</style><h1>SGR · 23 capturas de calidad y seguridad</h1><p>152 pruebas MySQL aprobadas. Capturas reales en una base local de demostración con datos ficticios. No acreditan despliegue AWS/PaaS.</p><nav>'
for r in reg:galeria+=f'<a href="#{r["archivo"]}">{html.escape(r["archivo"])}</a> · '
galeria+='</nav>'
for r in reg:galeria+=f'<article id="{r["archivo"]}"><h2>{html.escape(r["archivo"])}</h2><p>{html.escape(r["descripcion"])}</p><a href="{r["archivo"]}" target="_blank">Abrir PNG original</a><p><img loading="lazy" src="{r["archivo"]}" alt="{html.escape(r["descripcion"])}"></p></article>'
(E/'ABRIR_CAPTURAS.html').write_text(galeria,encoding='utf-8')
shutil.copy2(R/'docs/CALIDAD_Y_EVIDENCIAS.md',D/'SGR_Guia_Calidad.md')
with ZipFile(D/'SGR_Capturas_Calidad_Seguridad.zip','w',ZIP_DEFLATED) as z:
    for p in E.iterdir():
        if p.is_file() and not p.name.startswith('revision_'):z.write(p,p.name)
    z.write(R/'docs/CALIDAD_Y_EVIDENCIAS.md','LEEME_Calidad.md')
excluir={'.git','.agents','.codex','.aws','__pycache__','.venv','venv','private_evidencias','demo_private_evidencias','calidad_private_evidencias','.sgr_importaciones_pendientes','evidencias_seguridad'}
with ZipFile(D/'SGR_Proyecto_Calidad_Seguridad.zip','w',ZIP_DEFLATED) as z:
    for p in R.rglob('*'):
        if not p.is_file():continue
        rel=p.relative_to(R)
        if any(x in excluir for x in rel.parts):continue
        if p.name.startswith('.env') or p.suffix.lower() in {'.sqlite3','.pyc','.sql','.log','.zip'} or p.name.startswith('revision_pdf_'):continue
        z.write(p,Path('SGR_ProyectoIntegrado-main')/rel)
# Verificación de integridad y de exclusión de credenciales locales.
secretos=[]
for linea in (R/'.env.wamp').read_text(encoding='utf-8').splitlines():
    if '=' in linea:
        clave,valor=linea.split('=',1)
        if ('PASSWORD' in clave or 'SECRET' in clave) and len(valor.strip())>=8:secretos.append(valor.strip().encode())
for nombre in ['SGR_Proyecto_Calidad_Seguridad.zip','SGR_Capturas_Calidad_Seguridad.zip']:
    with ZipFile(D/nombre) as z:
        assert z.testzip() is None
        for info in z.infolist():
            assert not any(x in info.filename for x in ['.env.wamp','.sql','private_evidencias/','.sgr_importaciones_pendientes'])
            datos=z.read(info)
            assert not any(s in datos for s in secretos),'Credencial detectada; no entregar'
for p in D.iterdir():
    if not p.name.startswith('revision_'):print(p.name,p.stat().st_size)
