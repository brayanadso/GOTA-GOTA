from django.urls import path
from . import views

app_name = 'pagos'

urlpatterns = [
    path('prestamo/<int:prestamo_pk>/registrar/', views.registrar_pago,   name='registrar'),
    path('prestamo/<int:prestamo_pk>/historial/', views.historial_pagos,  name='historial'),
    path('comprobante/<int:pk>/',                 views.comprobante_pago, name='comprobante'),
]