from django.db import models
from django.conf import settings
from django.core.exceptions import PermissionDenied

class HistorialQuerySet(models.QuerySet):
    def update(self, **kwargs):
        raise PermissionDenied('El historial es de solo lectura.')
    def delete(self):
        raise PermissionDenied('El historial es de solo lectura.')

class EventoAuditoria(models.Model):
    fecha = models.DateTimeField(auto_now_add=True)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.PROTECT)
    entidad = models.CharField(max_length=100)
    objeto_id = models.CharField(max_length=80)
    accion = models.CharField(max_length=20)
    antes = models.JSONField(default=dict)
    despues = models.JSONField(default=dict)
    objects = HistorialQuerySet.as_manager()
    class Meta:
        ordering = ['-fecha', '-pk']
    def save(self, *args, **kwargs):
        if self.pk:
            raise PermissionDenied('No se permite modificar el historial.')
        return super().save(*args, **kwargs)
    def delete(self, *args, **kwargs):
        raise PermissionDenied('No se permite eliminar el historial.')

class ComentarioActividad(models.Model):
    actividad = models.ForeignKey('gestion.Actividad', on_delete=models.PROTECT, related_name='comentarios_calidad')
    autor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    texto = models.TextField(max_length=2000)
    fecha = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ['fecha', 'pk']
