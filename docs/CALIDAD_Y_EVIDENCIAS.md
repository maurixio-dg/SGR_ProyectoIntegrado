# SGR: calidad, seguridad y evidencias locales

Evaluación local del 8 de diciembre de 2026 (Chile). La fecha UTC exacta de ejecución está en evidencias_calidad/calidad_resultados.json.

## Resultado comprobado

152 pruebas aprobadas sobre MySQL 8.4.7 / InnoDB de Wamp, con datos sintéticos y una base de pruebas independiente. El registro completo se conserva en pruebas_mysql.txt. No es una certificación ISO ni una garantía de nota máxima o ausencia de fallos.

Se entregan 23 capturas reales. capturas.json identifica el resultado y la URL de cada una. Ninguna imagen representa un despliegue AWS comprobado.

## Cambios implementados

- Panel /calidad/: resultados reales de pruebas, motor de base de datos, migraciones, archivos de actividad ausentes, rendimiento y recuperación.
- Supervisor (SUP): consulta global de actividades, agenda, indicadores, informes y calidad. Sin escritura ni administración de usuarios.
- Auditor (AUD): las consultas anteriores, seguridad, bitácora y documentos formales. Sin escritura. Ambos perfiles pueden cerrar sesión y cambiar su propia contraseña.
- Delegado: puede validar felicitaciones y reconocimientos de su delegación. Los reclamos conservan revisión administrativa. Se verifica el ámbito en el servidor y se registra autor, fecha y fundamento. Validar no asigna puntos automáticos: la tasa municipal por documento no está definida.
- Reconocimientos formales admitidos como ítem especial del catálogo; se conserva el respaldo privado y su validación estructural.
- Actividades: búsqueda por código SGR-ACT, solicitud de corrección, reenvío conservando revisión, conversación con autor y fecha, rechazo 409 de versiones desactualizadas.
- Auditoría de cambios operativos y accesos denegados. El historial es de solo lectura en la aplicación; no es inmutable frente a acceso directo de un administrador de base de datos.
- CSV con fecha, filtros y ámbito; protección frente a fórmulas en celdas.
- Descarga de evidencia: permiso comprobado, attachment, no-store, nosniff; un archivo ausente produce 404.
- Validación de archivos: extensión, tamaño, firma y estructura Office. No equivale a análisis antivirus.
- Integridad: base local convertida de MyISAM a InnoDB (42 tablas), 87 relaciones de clave foránea; transacciones que revierten datos y auditoría juntas. Se generó respaldo local previo con los datos reales, fuera del paquete.

## Calidad del sistema: qué explicar

| Dimensión | Evidencia concreta | Límite |
|---|---|---|
| Adecuación funcional | Corrección, reenvío, búsqueda, revisión delegada | No se acredita la totalidad de las HU del PPT |
| Seguridad | Sesión, hash, permisos, CSRF, validación y descargas | HTTP local; falta prueba de producción |
| Confiabilidad e integridad | InnoDB, claves foráneas, rollback, 409 | Concurrencia probada para edición de actividades |
| Recuperabilidad | Respaldo SQL sintético restaurado; 42 tablas con contenido idéntico | No incluye archivos adjuntos ni AWS |
| Rendimiento | 60 solicitudes locales: 20 por ruta; mediana y p95 registrados | Secuenciales, sin carga concurrente ni SLA |
| Usabilidad | Detalle móvil de 390 px sin desborde horizontal | No es prueba completa de accesibilidad ni aceptación |
| Mantenibilidad | Aplicación calidad separada, migraciones y pruebas repetibles | Requiere revisión continua al cambiar requisitos |
| Trazabilidad | Actor, fecha, estados anteriores/nuevos y comentarios | Solo entidades y campos operativos declarados |

## Qué mostrar en la presentación

1. Abrir /calidad/ como administrador: indicar 152 pruebas y el entorno MySQL. Explicar las dimensiones de calidad de la tabla.
2. Abrir /seguridad/: usuario, rol, algoritmo de hash, sesión y CSRF. Hash es una función de derivación unidireccional; no es cifrado reversible. No mostrar contraseñas ni hashes completos de usuarios reales.
3. Descargar una evidencia propia y mostrar el 404 con un funcionario ajeno. Mostrar también el rechazo de un PDF falso y de un POST sin CSRF.
4. Mostrar Corrección solicitada, conversación y reenvío. Explicar que una segunda edición desactualizada devuelve 409 para evitar sobrescribir.
5. Entrar como Supervisor y mostrar informes; como Auditor, bitácora. Intentar una escritura: 403.
6. Entrar como Delegado y mostrar felicitación/reconocimiento validado y su historial. Otra delegación no puede validar el mismo documento.
7. Mostrar restauración y tiempos locales con sus límites, y la captura móvil.
8. Explicar SaaS, IaaS y PaaS; finalizar con privacidad y confidencialidad.

## Wamp y modelos de servicio

La aplicación real está en http://127.0.0.1:8001/ y la demostración sintética en http://127.0.0.1:8002/. Django sirve la web; Wamp proporciona MySQL. No se configuró Apache como servidor de Django. Los dos servidores se enlazan solamente a la interfaz local.

SaaS describe la entrega de software administrado al usuario. Esta demostración muestra el acceso web y perfiles del SGR; no demuestra un servicio comercial multicliente. IaaS aporta cómputo, red y almacenamiento administrados por el equipo. PaaS administra la infraestructura de ejecución. Wamp local no acredita IaaS ni PaaS. Los archivos deploy preparan alternativas; AWS/PaaS no están desplegados ni verificados en esta entrega.

## Privacidad, ética y normativa

Las capturas emplean identidades ficticias. ACM 1.6 y 1.7 orientan privacidad y confidencialidad: limitar el acceso a fines legítimos y proteger los datos. La Ley 21.459 se cita como marco sobre delitos informáticos, sin afirmar certificación de cumplimiento. OWASP y Django se usan como referencias de controles; no se realizó una auditoría completa OWASP.

Referencias: https://docs.djangoproject.com/en/stable/topics/security/ ; https://www.acm.org/code-of-ethics ; https://aws.amazon.com/types-of-cloud-computing/ ; https://www.bcn.cl/leychile/navegar?idNorma=1177743 ; https://owasp.org/www-project-top-ten/ .

## Pendientes que no deben presentarse como terminados

- Calendario parametrizado de feriados, reglas completas de frecuencia e inactividad y ciclo configurable de alertas.
- Versionado de metas con vigencia histórica; cierre/reapertura auditada y bloqueo uniforme en todos los módulos.
- Historial y motivo de reasignación de agenda; filtros territoriales/fechas completos según todas las HU.
- Verificación transversal de catálogos/contactos/organizaciones y de todos los criterios de aceptación del PPT.
- Pruebas de aceptación con usuarios, accesibilidad integral, carga concurrente a escala, operación y restauración de archivos adjuntos en producción.
- Despliegue externo, HTTPS público, red, monitoreo y respaldo operativo. El panel informa correctamente DEBUG y cookies Secure del HTTP local.
- El respaldo SQL original referencia una evidencia de actividad cuyo archivo no estaba en el proyecto. El panel local la informa como faltante; se necesita el archivo original para recuperarla.

## Repetir las comprobaciones

Desde la carpeta del proyecto y con el entorno Python instalado:

    python manage.py check --database=default --settings=config.settings_local
    python manage.py migrate --settings=config.settings_local
    python scripts/iniciar_wamp_local.py

Las credenciales están en .env.wamp del equipo y se excluyen del ZIP. En otro equipo, crear claves propias y configurar su MySQL; no usar la base real para demostraciones o pruebas. config/settings_calidad.py identifica las bases sintéticas y requiere permisos sobre esas bases específicas.

    python scripts/probar_calidad.py

Este comando crea y elimina su base de pruebas temporal. Los scripts preparar_calidad_demo.py y preparar_perfiles_demo.py son exclusivamente para la base sintética. capturar_calidad.py modifica registros ficticios; no apuntarlo a la base real.
