from django.urls import path
from . import views
app_name='calidad'
urlpatterns=[path('',views.panel,name='panel'),path('auditoria/',views.auditoria,name='auditoria'),path('actividad/<int:pk>/comentar/',views.comentar,name='comentar')]
