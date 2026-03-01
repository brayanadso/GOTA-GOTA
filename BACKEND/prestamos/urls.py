from django.urls import path
from . import views

app_name = 'prestamos'

urlpatterns = [
    path('', views.lista_prestamos, name='lista'),
    path('crear/', views.crear_prestamo, name='crear'),
    path('<int:pk>/', views.detalle_prestamo, name='detalle'),
    path('vencidos/', views.prestamos_vencidos, name='vencidos'),
    path('configuracion/', views.configuracion, name='configuracion'),
]