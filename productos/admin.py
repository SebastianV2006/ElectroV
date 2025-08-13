from django.contrib import admin
from .models import Categoria, Producto

@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'precio', 'descuento', 'cantidad', 'categoria')
    list_editable = ('descuento',)  # Para poder editar el descuento directamente en la lista
    search_fields = ('nombre',)
    list_filter = ('categoria',)  # Opcional: para filtrar por categoría en el admin

@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ('nombre',)
