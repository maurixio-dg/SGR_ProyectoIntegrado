# SaaS, IaaS y PaaS en SGR

SaaS: el usuario utiliza el SGR por navegador, con sesiones, roles y evidencias privadas. Esta versión no implementa cobros ni aislamiento entre municipios independientes. Una delegación es un ámbito municipal, no un tenant comercial.

IaaS: el README original describe AWS EC2. El equipo administra sistema operativo, Nginx, aplicación y MariaDB. Se incluye sgr-django.service para sustituir runserver por Gunicorn. No se ha conectado ni modificado AWS en esta revisión.

PaaS: alternativa de plataforma administrada, no un módulo de Django. Se incluye Procfile como plantilla para una plataforma Linux que ejecute procesos web. Se debe adaptar el puerto exigido por el proveedor. No está desplegada ni probada en un proveedor PaaS.

## Preparación de publicación
1. Crear usuario de servicio sgr y copiar el proyecto a /opt/sgr; conservar respaldo previo.
2. Crear venv e instalar deploy/requirements-production.txt; requiere bibliotecas nativas de MariaDB.
3. Definir DJANGO_SECRET_KEY, DJANGO_DEBUG=False, DJANGO_ALLOWED_HOSTS=44.209.163.125, DJANGO_CSRF_TRUSTED_ORIGINS=https://44.209.163.125 y SGR_DB_* en /etc/sgr/sgr.env, permisos 600; no versionar secretos ni credenciales de usuarios.
4. Ejecutar manage.py check --deploy, migrate y collectstatic. Conceder escritura al servicio solo en private_evidencias.
5. Adaptar e instalar sgr-django.service; adaptar los bloques nginx-locations.conf al server HTTPS ya existente. No reemplazar certificados con valores de ejemplo.
6. El puerto 8000 solo debe aceptar tráfico del proxy. MariaDB no debe quedar expuesta a Internet. Nginx debe sobrescribir X-Forwarded-Proto.
7. Comprobar login/logout, permisos y descargas desde HTTPS y revisar journalctl del servicio. Los logs acceso_rechazado son operativos, no auditoría inmutable.
8. PaaS requiere base de datos compatible, almacenamiento privado persistente compartido entre instancias, TLS y estrategia para estáticos. El disco efímero perdería evidencias; no desplegar esta variante sin resolverlo.
9. Respaldar MariaDB y archivos privados; comprobar restauración en otra base. No se ha medido RPO/RTO ni disponibilidad.

## Evidencia pendiente
Consola EC2, reglas de red, certificado público, estado de servicio y restauración real. Las capturas locales no demuestran estos puntos.

Fuentes: https://aws.amazon.com/types-of-cloud-computing/ y https://docs.djangoproject.com/en/6.1/howto/deployment/checklist/
