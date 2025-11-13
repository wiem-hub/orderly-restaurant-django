# menu/urls.py
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import MenuItemViewSet, CategoryViewSet, MenuClientView   # ← garde MenuClientView

router = DefaultRouter()
router.register(r'menu', MenuItemViewSet)
router.register(r'categories', CategoryViewSet)

urlpatterns = [
    # PAGE JOLIE EN PREMIER → http://127.0.0.1:8000/menu/
    path('', MenuClientView.as_view(), name='menu_client'),
    
    # API ensuite → http://127.0.0.1:8000/menu/api/  (ou /api/menu/)
    path('api/', include(router.urls)),
]