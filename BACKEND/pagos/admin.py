from django.contrib import admin
from .models import Pago

@admin.register(Pago)
class PagoAdmin(admin.ModelAdmin):
    list_display = ['prestamo', 'monto', 'fecha_pago', 'metodo_pago', 'estado']
    list_filter = ['estado', 'metodo_pago']