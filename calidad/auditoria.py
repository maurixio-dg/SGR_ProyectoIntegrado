from contextvars import ContextVar
from django.db.models.signals import pre_save, post_save, post_delete
from django.dispatch import receiver
from .models import EventoAuditoria
actor_actual = ContextVar('actor_auditoria', default=None)
# Solo campos operativos: nunca contraseñas, tokens, teléfonos ni texto de evidencias.
CAMPOS = {'estado','rol','is_active','delegacion_id','funcionario_id','responsable_id','periodo_id','fecha_inicio','fecha_fin','fecha','fecha_actividad','meta_cantidad','ponderacion','activo','tipo','cargo_id','funcion_id','tope_porcentaje'}
ENTIDADES = {'gestion.actividad','gestion.agendacompromiso','gestion.periodo','gestion.metaindicador','gestion.configuracionmetasgr','gestion.ausenciasgr','usuarios.usuario','calidad.comentarioactividad'}
def resumen(obj):
    return {k:str(getattr(obj,k)) for k in CAMPOS if hasattr(obj,k)}
def registrar(entidad,objeto_id,accion,antes=None,despues=None):
    return EventoAuditoria.objects.create(actor_id=actor_actual.get(),entidad=entidad,objeto_id=str(objeto_id),accion=accion,antes=antes or {},despues=despues or {})
@receiver(pre_save)
def previo(sender,instance,raw=False,**kwargs):
    if raw or sender._meta.label_lower not in ENTIDADES: return
    viejo = sender.objects.filter(pk=instance.pk).first() if instance.pk else None
    instance._antes_auditoria = resumen(viejo) if viejo else {}
@receiver(post_save)
def posterior(sender,instance,created,raw=False,**kwargs):
    if raw or sender._meta.label_lower not in ENTIDADES: return
    antes=getattr(instance,'_antes_auditoria',{})
    despues=resumen(instance)
    if created or antes!=despues:
        registrar(sender._meta.label_lower,instance.pk,'CREAR' if created else 'MODIFICAR',antes,despues)
@receiver(post_delete)
def borrado(sender,instance,**kwargs):
    if sender._meta.label_lower in ENTIDADES:
        registrar(sender._meta.label_lower,instance.pk,'ELIMINAR',resumen(instance),{})
class AuditoriaMiddleware:
    def __init__(self,get_response): self.get_response=get_response
    def __call__(self,request):
        usuario=getattr(request,'user',None)
        token=actor_actual.set(usuario.pk if usuario and usuario.is_authenticated else None)
        try:
            respuesta=self.get_response(request)
            if respuesta.status_code in (403,404) and usuario and usuario.is_authenticated:
                vista=getattr(getattr(request,'resolver_match',None),'view_name','sin_ruta')
                registrar('acceso',vista,'DENEGADO',despues={'estado':respuesta.status_code})
            return respuesta
        finally: actor_actual.reset(token)
