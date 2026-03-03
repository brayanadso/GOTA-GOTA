from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import Cliente
from .forms import ClienteForm


@login_required
def lista_clientes(request):
    buscar = request.GET.get('q', '')
    clientes = Cliente.objects.filter(activo=True)
    if buscar:
        clientes = clientes.filter(
            Q(nombre__icontains=buscar) |
            Q(apellido__icontains=buscar) |
            Q(cedula__icontains=buscar) |
            Q(telefono__icontains=buscar)
        )
    return render(request, 'clientes/lista.html', {'clientes': clientes, 'buscar': buscar})


@login_required
def detalle_cliente(request, pk):
    cliente = get_object_or_404(Cliente, pk=pk)
    prestamos = cliente.prestamos.order_by('-creado_en')
    return render(request, 'clientes/detalle.html', {'cliente': cliente, 'prestamos': prestamos})


@login_required
def crear_cliente(request):
    if request.method == 'POST':
        form = ClienteForm(request.POST, request.FILES)
        if form.is_valid():
            cliente = form.save()
            messages.success(request, f'Cliente {cliente.nombre_completo} registrado.')
            return redirect('clientes:detalle', pk=cliente.pk)
    else:
        form = ClienteForm()
    return render(request, 'clientes/form.html', {'form': form, 'titulo': 'Nuevo Cliente'})


@login_required
def editar_cliente(request, pk):
    cliente = get_object_or_404(Cliente, pk=pk)
    if request.method == 'POST':
        form = ClienteForm(request.POST, request.FILES, instance=cliente)
        if form.is_valid():
            form.save()
            messages.success(request, 'Datos actualizados correctamente.')
            return redirect('clientes:detalle', pk=cliente.pk)
    else:
        form = ClienteForm(instance=cliente)
    return render(request, 'clientes/form.html', {'form': form, 'titulo': 'Editar Cliente'})


@login_required
def eliminar_cliente(request, pk):
    cliente = get_object_or_404(Cliente, pk=pk)
    if request.method == 'POST':
        nombre = cliente.nombre_completo
        cliente.delete()
        messages.success(request, f'Cliente {nombre} eliminado.')
        return redirect('clientes:lista')
    return redirect('clientes:detalle', pk=pk)