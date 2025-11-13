# menu/views.py
from rest_framework import viewsets,permissions
from rest_framework.permissions import IsAuthenticatedOrReadOnly, IsAdminUser
from .models import MenuItem, Category
from .serializers import MenuItemSerializer, CategorySerializer
from django.views.generic import ListView
from .models import MenuItem

class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

class MenuItemViewSet(viewsets.ModelViewSet):
    queryset = MenuItem.objects.select_related('category').all()
    serializer_class = MenuItemSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
   
class MenuClientView(ListView):
    model = MenuItem
    template_name = 'menu_client.html'
    context_object_name = 'items'
    queryset = MenuItem.objects.select_related('category').order_by('category__name', 'name')