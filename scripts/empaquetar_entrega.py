from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
R=Path(__file__).resolve().parent.parent
D=Path('C:/workspace/SGR_entrega')
D.mkdir(exist_ok=True)
with ZipFile(D/'SGR_Proyecto_Seguridad.zip','w',ZIP_DEFLATED) as z:
    for p in R.rglob('*'):
        if not p.is_file(): continue
        rel=p.relative_to(R)
        if any(x in {'.git','__pycache__','.venv','venv','private_evidencias','demo_private_evidencias'} for x in rel.parts): continue
        if p.name.startswith('.env') or p.suffix in {'.sqlite3','.pyc','.sql'} or p.name.startswith('revision_pdf_'): continue
        z.write(p,Path('SGR_ProyectoIntegrado-main')/rel)
import shutil
shutil.copy2(R/'evidencias_seguridad/SGR_Evidencias_Seguridad.pdf',D/'SGR_Evidencias_Seguridad.pdf')
with ZipFile(D/'SGR_Capturas_Seguridad.zip','w',ZIP_DEFLATED) as z:
    for p in (R/'evidencias_seguridad').iterdir():
        if p.is_file() and not p.name.startswith('revision_pdf_'):
            z.write(p,p.name)
for p in D.iterdir(): print(p.name,p.stat().st_size)
