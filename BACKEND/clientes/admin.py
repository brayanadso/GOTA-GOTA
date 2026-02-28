from django.contrib import admin
from .models import Cliente


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'apellido', 'cedula', 'telefono', 'prestamos_activos', 'activo']
    list_filter = ['activo']
    search_fields = ['nombre', 'apellido', 'cedula', 'telefono']
    list_editable = ['activo']