"""Validación estructural; no sustituye un análisis antivirus."""
from pathlib import Path
from zipfile import ZipFile, BadZipFile
from django.core.exceptions import ValidationError

EXTENSIONES = {'.pdf', '.jpg', '.jpeg', '.png', '.docx', '.xlsx'}
MAX_BYTES = 5 * 1024 * 1024

def validar_evidencia(archivo):
    if not archivo:
        return
    extension = Path(archivo.name).suffix.lower()
    if extension not in EXTENSIONES:
        raise ValidationError('Tipo de archivo no permitido.')
    if archivo.size > MAX_BYTES:
        raise ValidationError('La evidencia no puede superar 5 MB.')
    if archivo.size == 0:
        raise ValidationError('El archivo está vacío.')
    posicion = archivo.tell()
    try:
        archivo.seek(0)
        cabecera = archivo.read(16)
        firmas = {'.pdf': b'%PDF-', '.png': b'\x89PNG\r\n\x1a\n', '.jpg': b'\xff\xd8\xff', '.jpeg': b'\xff\xd8\xff'}
        if extension in firmas and not cabecera.startswith(firmas[extension]):
            raise ValidationError('El contenido no coincide con la extensión del archivo.')
        if extension in {'.docx', '.xlsx'}:
            archivo.seek(0)
            try:
                with ZipFile(archivo) as paquete:
                    entradas = paquete.infolist()
                    nombres = {i.filename for i in entradas}
                    principal = 'word/document.xml' if extension == '.docx' else 'xl/workbook.xml'
                    if '[Content_Types].xml' not in nombres or principal not in nombres:
                        raise ValidationError('Documento Office no válido.')
                    if len(entradas) > 2000 or sum(i.file_size for i in entradas) > 50 * 1024 * 1024:
                        raise ValidationError('Documento comprimido demasiado grande.')
                    if any('vbaproject' in n.lower() or n.startswith('/') or '..' in n.split('/') for n in nombres):
                        raise ValidationError('El documento contiene elementos no permitidos.')
            except (BadZipFile, OSError):
                raise ValidationError('Documento Office no válido.')
    finally:
        archivo.seek(posicion)
