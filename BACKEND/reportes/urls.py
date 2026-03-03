from django.urls import path
from . import views

app_name = 'reportes'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('prestamos/', views.reporte_prestamos, name='reporte_prestamos'),
    path('calculadora/', views.calculadora, name='calculadora'),
]