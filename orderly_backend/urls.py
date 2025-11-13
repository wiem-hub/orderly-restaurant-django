from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from dashboard.views import HomeView, admin_panel

urlpatterns = [
    path('admin/', admin.site.urls),                    
    path('', HomeView.as_view(), name='home'),
    path('menu/', include('menu.urls')),
    path('admin-panel/', admin_panel, name='admin_panel'),  # ← LOGIN + PANEL
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)