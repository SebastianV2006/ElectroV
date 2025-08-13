from django.urls import path
from . import views

urlpatterns = [
    # Página de inicio
    path('', views.inicio, name='inicio'),

    # Productos
    path('productos/', views.ProductoListView.as_view(), name='productos'),
    path('producto/<int:pk>/', views.ProductoDetailView.as_view(), name='detalle_producto'),
    path('producto/nuevo/', views.ProductoCreateView.as_view(), name='producto_crear'),
    path('producto/editar/<int:pk>/', views.ProductoUpdateView.as_view(), name='producto_editar'),
    path('producto/eliminar/<int:pk>/', views.ProductoDeleteView.as_view(), name='producto_eliminar'),

    # Filtrar por categoría
    path('categoria/<int:categoria_id>/', views.filtrar_por_categoria, name='filtrar_por_categoria'),

    # Carrito de compras
    path('carrito/', views.ver_carrito, name='ver_carrito'),
    path('carrito/agregar/<int:producto_id>/', views.agregar_al_carrito, name='agregar_al_carrito'),
    path('carrito/eliminar/<int:producto_id>/', views.eliminar_del_carrito, name='eliminar_del_carrito'),
    path('carrito/vaciar/', views.vaciar_carrito, name='vaciar_carrito'),
    path('carrito/descuento/', views.aplicar_descuento, name='aplicar_descuento'),

    # Contacto
    path('contacto/', views.contacto, name='contacto'),

    # Búsqueda
    path('buscar/', views.buscar_productos, name='buscar_productos'),

    # Proceso de compra
    path('checkout/', views.checkout, name='checkout'),
    path('procesar-compra/', views.procesar_compra, name='procesar_compra'),
]
