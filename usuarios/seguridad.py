import logging
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.contrib.auth.hashers import identify_hasher
from django.core.exceptions import PermissionDenied
from django.shortcuts import render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET

logger = logging.getLogger('sgr.seguridad')

class SeguridadRespuestaMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        respuesta = self.get_response(request)
        if getattr(request, 'user', None) and request.user.is_authenticated:
            respuesta['Cache-Control'] = 'private, no-store'
        if respuesta.status_code in (403, 404):
            # No registrar tokens, contraseñas, parámetros ni contenido personal.
            ruta = getattr(getattr(request, 'resolver_match', None), 'view_name', 'sin_ruta')
            logger.warning('acceso_rechazado estado=%s vista=%s', respuesta.status_code, ruta)
        return respuesta

@login_required
@require_GET
@never_cache
def panel_seguridad(request):
    if not (request.user.is_superuser or request.user.rol in ('ADMIN', 'AUD')):
        raise PermissionDenied('Este panel requiere rol Administrador.')
    try:
        algoritmo = identify_hasher(request.user.password).algorithm
    except ValueError:
        algoritmo = 'Contraseña no utilizable'
    controles = [
        ('Sesión autenticada', request.user.is_authenticated),
        ('Cookie de sesión HttpOnly', settings.SESSION_COOKIE_HTTPONLY),
        ('Cookie de sesión Secure (HTTPS)', settings.SESSION_COOKIE_SECURE),
        ('Cookie CSRF Secure (HTTPS)', settings.CSRF_COOKIE_SECURE),
        ('Redirección obligatoria a HTTPS', settings.SECURE_SSL_REDIRECT),
        ('Middleware CSRF activo', 'django.middleware.csrf.CsrfViewMiddleware' in settings.MIDDLEWARE),
        ('Protección de tipo MIME', settings.SECURE_CONTENT_TYPE_NOSNIFF),
        ('Protección contra marcos', settings.X_FRAME_OPTIONS == 'DENY'),
        ('DEBUG desactivado', not settings.DEBUG),
    ]
    return render(request, 'usuarios/seguridad.html', {
        'controles': controles, 'algoritmo': algoritmo,
        'duracion': settings.SESSION_COOKIE_AGE // 60,
        'entorno': ('Demostración local' if settings.SETTINGS_MODULE.endswith('settings_demo') else 'Local con Wamp / MySQL' if settings.SETTINGS_MODULE.endswith(('settings_local', 'settings_calidad')) else 'Configuración del despliegue'),
        'motor': settings.DATABASES['default']['ENGINE'].rsplit('.', 1)[-1],
    })
