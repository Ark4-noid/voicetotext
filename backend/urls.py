from django.contrib import admin
from django.urls import path, include  # Agrega 'include' para incluir rutas de otras apps
from django.conf import settings
from django.conf.urls.static import static  # Para servir archivos estáticos y media en desarrollo

urlpatterns = [
    path('admin/', admin.site.urls),  # Ruta al panel de administración
    path('api/voicetotext/', include('voicetotext.urls')),  # Incluye las rutas de tu app 'voicetotext'
]

# Para servir archivos media durante el desarrollo
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
