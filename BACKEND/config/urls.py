from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    # path('', include('reportes.urls', namespace='reportes')),        # ← comentada
    path('clientes/', include('clientes.urls', namespace='clientes')), # ← activa
    # path('prestamos/', include('prestamos.urls', namespace='prestamos')), # ← comentada
    # path('pagos/', include('pagos.urls', namespace='pagos')),             # ← comentada
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)