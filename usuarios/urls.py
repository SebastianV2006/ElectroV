from django.urls import path
from . import views

urlpatterns = [
    path('registro/', views.register, name='registro'),
    path('perfil/', views.ver_perfil, name='ver_perfil'),
    path('perfil/editar/', views.editar_perfil, name='editar_perfil'),
]
