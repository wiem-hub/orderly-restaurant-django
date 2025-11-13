# menu/admin.py
from django.contrib import admin
from .models import MenuItem, Category

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)

@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'category')
    list_filter = ('category','price',)
    search_fields = ('name',)
    readonly_fields = ('created_at',)