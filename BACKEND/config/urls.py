from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('login/',  auth_views.LoginView.as_view(template_name='auth/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    path('',          include('reportes.urls',  namespace='reportes')),
    path('clientes/', include('clientes.urls',  namespace='clientes')),
    path('prestamos/',include('prestamos.urls', namespace='prestamos')),
    path('pagos/',    include('pagos.urls',     namespace='pagos')),
    
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)