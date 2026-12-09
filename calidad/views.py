import json
from pathlib import Path
from django import forms
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import connection
from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.http import require_POST, require_GET
from gestion.actividades_eva3 import actividades_visibles
from .models import EventoAuditoria, ComentarioActividad

def exigir_admin(user, roles=('ADMIN', 'AUD')):
    if not (user.is_superuser or user.rol in roles):
        raise PermissionDenied('Solo Administración puede consultar la calidad global.')

@login_required
@require_GET
def panel(request):
    exigir_admin(request.user, ('ADMIN', 'SUP', 'AUD'))
    from gestion.models import Actividad
    from django.db.migrations.executor import MigrationExecutor
    executor=MigrationExecutor(connection)
    pendientes=len(executor.migration_plan(executor.loader.graph.leaf_nodes()))
    informe=None
    archivo=Path(settings.BASE_DIR)/'evidencias_calidad'/'calidad_resultados.json'
    if archivo.is_file():
        informe=json.loads(archivo.read_text(encoding='utf-8'))
    archivos=Actividad.objects.exclude(evidencia='').values_list('evidencia',flat=True)
    faltantes=sum(not (Path(settings.MEDIA_ROOT)/nombre).is_file() for nombre in archivos)
    return render(request,'calidad/panel.html',{'motor':connection.vendor,'migraciones':pendientes,'faltantes':faltantes,'informe':informe,'eventos':EventoAuditoria.objects.count()})

@login_required
@require_GET
def auditoria(request):
    exigir_admin(request.user)
    entidad=request.GET.get('entidad','').strip()[:100]
    accion=request.GET.get('accion','').strip()[:20]
    registros=EventoAuditoria.objects.select_related('actor')
    if entidad: registros=registros.filter(entidad=entidad)
    if accion: registros=registros.filter(accion=accion)
    return render(request,'calidad/auditoria.html',{'pagina':Paginator(registros,30).get_page(request.GET.get('pagina')),'entidad':entidad,'accion':accion})

class ComentarioForm(forms.Form):
    texto=forms.CharField(min_length=3,max_length=2000,strip=True)

@login_required
@require_POST
def comentar(request,pk):
    actividad=get_object_or_404(actividades_visibles(request.user),pk=pk)
    formulario=ComentarioForm(request.POST)
    if formulario.is_valid():
        ComentarioActividad.objects.create(actividad=actividad,autor=request.user,texto=formulario.cleaned_data['texto'])
        messages.success(request,'Comentario registrado en el historial.')
    else:
        messages.error(request,'Escriba un comentario de entre 3 y 2000 caracteres.')
    return redirect('gestion:detalle_actividad',pk=pk)
