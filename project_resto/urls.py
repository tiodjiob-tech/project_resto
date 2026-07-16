
from django.contrib import admin
from django.urls import path , include
from django.conf import settings
from django.conf.urls.static import static 
# from CLIENTS.views import service_worker

from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect

def home_redirect(request):
    return redirect('/CLIENTS/accueil/')  # 🔥 ta page par défaut



urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home_redirect),  # 🔥 page par défaut
    path('CLIENTS/', include('CLIENTS.urls')),
    path('', include('pwa.urls')),
    # path('serviceworker.js', service_worker, name='service_worker'),
]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )