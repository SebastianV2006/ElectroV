from django.db import models
from decimal import Decimal

class Categoria(models.Model):
    nombre = models.CharField(max_length=100)

    def __str__(self):
        return self.nombre

class Producto(models.Model):
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField()
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    cantidad = models.PositiveIntegerField(default=0)
    imagen = models.ImageField(upload_to='productos/', blank=True, null=True)
    categoria = models.ForeignKey(Categoria, on_delete=models.CASCADE)
    descuento = models.PositiveIntegerField(default=0) 
    
    es_destacado = models.BooleanField(default=False, verbose_name="¿Es destacado?")
    
    def precio_con_descuento(self):
        if self.descuento > 0:
            descuento_decimal = Decimal(self.descuento) / Decimal('100')
            return self.precio * (Decimal('1') - descuento_decimal)
        return self.precio

    def __str__(self):
        return self.nombre  

class Contacto(models.Model):
    nombre = models.CharField(max_length=100)
    email = models.EmailField()
    mensaje = models.TextField()
    imagen = models.ImageField(upload_to='contacto/', blank=True, null=True)
    
    def __str__(self):
        return f"Mensaje de {self.nombre}"
