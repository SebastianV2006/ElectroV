# models.py
from django.contrib.auth.models import User
from django.db import models

def foto_perfil_path(instance, filename):
    # Guarda la imagen en /media/perfiles/usuario_<id>/<nombre_archivo>
    return f'perfiles/usuario_{instance.usuario.id}/{filename}'

class Perfil(models.Model):
    usuario = models.OneToOneField(User, on_delete=models.CASCADE)
    telefono = models.CharField(max_length=15, blank=True, null=True)
    direccion = models.CharField(max_length=255, blank=True, null=True)
    foto = models.ImageField(upload_to='perfiles/', blank=True, null=True)
    
    def save(self, *args, **kwargs):
        if not self.foto:
            self.foto.name = 'img/default-avatar.png'
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Perfil de {self.usuario.username}"
