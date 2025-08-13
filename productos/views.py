from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from .models import Producto, Categoria
from django.contrib.auth.mixins import LoginRequiredMixin
from .forms import ProductoForm, ContactoForm
from django.contrib.admin.views.decorators import staff_member_required
from django.utils.decorators import method_decorator
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.contrib import messages
from decimal import Decimal
from django.core.paginator import Paginator

# Página de inicio
def inicio(request):
    productos_destacados = Producto.objects.filter(es_destacado=True)[:8]
    return render(request, 'inicio.html', {
        'productos_destacados': productos_destacados
    })

# Lista de productos con paginación
class ProductoListView(ListView):
    model = Producto
    template_name = 'productos/lista.html'
    context_object_name = 'productos'
    paginate_by = 6

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categorias'] = Categoria.objects.all()
        context['categoria_actual'] = None
        return context

# Filtrar por categoría con paginación
def filtrar_por_categoria(request, categoria_id):
    categoria = get_object_or_404(Categoria, pk=categoria_id)
    productos = Producto.objects.filter(categoria=categoria)
    categorias = Categoria.objects.all()

    paginator = Paginator(productos, 6)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'productos/lista.html', {
        'productos': page_obj,
        'categorias': categorias,
        'categoria_actual': categoria,
        'is_paginated': page_obj.has_other_pages(),
        'page_obj': page_obj
    })

# Detalle de producto
class ProductoDetailView(DetailView):
    model = Producto
    template_name = 'productos/detalle.html'

# Crear producto
@method_decorator(staff_member_required, name='dispatch')
class ProductoCreateView(LoginRequiredMixin, CreateView):
    model = Producto
    form_class = ProductoForm
    template_name = 'productos/formulario.html'
    success_url = reverse_lazy('productos')

# Editar producto
@method_decorator(staff_member_required, name='dispatch')
class ProductoUpdateView(LoginRequiredMixin, UpdateView):
    model = Producto
    form_class = ProductoForm
    template_name = 'productos/formulario.html'
    success_url = reverse_lazy('productos')

# Eliminar producto
@method_decorator(staff_member_required, name='dispatch')
class ProductoDeleteView(LoginRequiredMixin, DeleteView):
    model = Producto
    template_name = 'productos/eliminar.html'
    success_url = reverse_lazy('productos')

# Agregar al carrito con control de stock
def agregar_al_carrito(request, producto_id):
    producto = get_object_or_404(Producto, id=producto_id)

    if producto.cantidad > 0:
        carrito = request.session.get('carrito', {})
        if not isinstance(carrito, dict):
            carrito = {}

        if str(producto_id) in carrito:
            carrito[str(producto_id)]['cantidad'] += 1
        else:
            carrito[str(producto_id)] = {
                'nombre': producto.nombre,
                'precio': float(producto.precio),
                'cantidad': 1
            }

        producto.cantidad -= 1
        producto.save()

        request.session['carrito'] = carrito
        messages.success(request, f"{producto.nombre} agregado al carrito.")
    else:
        messages.error(request, "No hay unidades disponibles de este producto.")

    return redirect('productos')

# Ver carrito
def ver_carrito(request):
    carrito = request.session.get('carrito', {})

    # Validar que carrito sea un dict
    if not isinstance(carrito, dict):
        carrito = {}
        request.session['carrito'] = carrito

    descuento_global = request.session.get('descuento_global', 0)
    try:
        descuento_global_decimal = Decimal(descuento_global) / Decimal('100')
    except:
        descuento_global_decimal = Decimal('0')

    carrito_items = []
    total = Decimal('0.00')
    monto_descuento = Decimal('0.00')

    for producto_id_str, item in carrito.items():
        try:
            producto_id = int(producto_id_str)
            producto = get_object_or_404(Producto, id=producto_id)
        except (ValueError, TypeError):
            continue

        cantidad = item.get('cantidad', 0)
        subtotal = producto.precio * cantidad

        # Aplicar descuento global
        if descuento_global_decimal > 0:
            descuento = subtotal * descuento_global_decimal
            subtotal -= descuento
            monto_descuento += descuento

        carrito_items.append({
            'producto': producto,
            'cantidad': cantidad,
            'subtotal': subtotal
        })
        total += subtotal

    context = {
        'carrito_items': carrito_items,
        'total': total,
        'monto_descuento': monto_descuento,
        'total_final': total,
        'descuento_global': int(descuento_global)
    }
    return render(request, 'productos/carrito.html', context)

# Eliminar producto del carrito
def eliminar_del_carrito(request, producto_id):
    carrito = request.session.get('carrito', {})
    producto = get_object_or_404(Producto, id=producto_id)

    if str(producto_id) in carrito:
        cantidad_en_carrito = carrito[str(producto_id)]['cantidad']
        producto.cantidad += cantidad_en_carrito
        producto.save()

        del carrito[str(producto_id)]
        request.session['carrito'] = carrito
        messages.success(request, f"{producto.nombre} eliminado del carrito.")

    return redirect('ver_carrito')

# Vaciar carrito
def vaciar_carrito(request):
    carrito = request.session.get('carrito', {})

    for prod_id, datos in carrito.items():
        producto = get_object_or_404(Producto, id=prod_id)
        producto.cantidad += datos['cantidad']
        producto.save()

    request.session['carrito'] = {}
    messages.success(request, "El carrito ha sido vaciado.")
    return redirect('ver_carrito')

# Aplicar descuento (reforzado)
@staff_member_required
def aplicar_descuento(request):
    if request.method == "POST":
        try:
            descuento = int(request.POST.get('descuento', 0))
            if 0 <= descuento <= 100:
                request.session['descuento_global'] = descuento
                messages.success(request, f"Descuento global del {descuento}% aplicado a todos los productos.")
            else:
                messages.error(request, "El descuento debe estar entre 0 y 100.")
        except ValueError:
            messages.error(request, "Descuento inválido.")
    return redirect('ver_carrito')

# Contacto
def contacto(request):
    if request.method == 'POST':
        form = ContactoForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Tu mensaje ha sido enviado. Gracias por contactarnos.')
            return redirect('inicio')
    else:
        form = ContactoForm()
    return render(request, 'contacto.html', {'form': form})

# Buscar productos
def buscar_productos(request):
    query = request.GET.get('q')
    productos = Producto.objects.none()
    if query:
        productos = Producto.objects.filter(
            Q(nombre__icontains=query) | Q(descripcion__icontains=query)
        )

    categorias = Categoria.objects.all()
    paginator = Paginator(productos, 6)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'productos/lista.html', {
        'productos': page_obj,
        'categorias': categorias,
        'categoria_actual': None,
        'query': query,
        'is_paginated': page_obj.has_other_pages(),
        'page_obj': page_obj
    })

# Checkout
def checkout(request):
    return render(request, 'productos/checkout.html')

# Procesar compra
def procesar_compra(request):
    if request.method == 'POST':
        messages.success(request, '¡Tu pedido ha sido procesado exitosamente!')
        request.session['carrito'] = {}
        return redirect('inicio')
    return redirect('checkout')
