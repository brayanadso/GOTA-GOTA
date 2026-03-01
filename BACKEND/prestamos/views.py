from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.utils import timezone
from .models import Prestamo, Cuota, ConfiguracionGlobal
from .forms import PrestamoForm, ConfiguracionForm


@login_required
def lista_prestamos(request):
    estado = request.GET.get('estado', 'activo')
    buscar = request.GET.get('q', '')
    prestamos = Prestamo.objects.select_related('cliente').all()
    if estado:
        prestamos = prestamos.filter(estado=estado)
    if buscar:
        prestamos = prestamos.filter(
            Q(cliente__nombre__icontains=buscar) |
            Q(cliente__apellido__icontains=buscar) |
            Q(cliente__cedula__icontains=buscar)
        )
    return render(request, 'prestamos/lista.html', {
        'prestamos': prestamos, 'estado_sel': estado, 'buscar': buscar
    })


@login_required
def detalle_prestamo(request, pk):
    prestamo = get_object_or_404(Prestamo.objects.select_related('cliente'), pk=pk)
    cuotas = prestamo.cuotas.all()
    pagos = prestamo.pagos.filter(estado='confirmado').order_by('-fecha_pago')
    return render(request, 'prestamos/detalle.html', {
        'prestamo': prestamo, 'cuotas': cuotas, 'pagos': pagos, 'hoy': timezone.now().date()
    })


@login_required
def crear_prestamo(request):
    initial = {'tasa_interes': ConfiguracionGlobal.get_tasa()}
    cliente_id = request.GET.get('cliente')
    if cliente_id:
        initial['cliente'] = cliente_id

    if request.method == 'POST':
        form = PrestamoForm(request.POST)
        if form.is_valid():
            prestamo = form.save(commit=False)
            prestamo.creado_por = request.user
            prestamo.save()
            messages.success(request, f'Préstamo creado. Se generaron {prestamo.num_cuotas} cuotas.')
            return redirect('prestamos:detalle', pk=prestamo.pk)
    else:
        form = PrestamoForm(initial=initial)
    return render(request, 'prestamos/form.html', {'form': form, 'titulo': 'Nuevo Préstamo'})


@login_required
def configuracion(request):
    if not request.user.is_staff:
        messages.error(request, 'No tienes permisos.')
        return redirect('prestamos:lista')
    config, _ = ConfiguracionGlobal.objects.get_or_create(id=1)
    if request.method == 'POST':
        form = ConfiguracionForm(request.POST, instance=config)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.actualizado_por = request.user
            obj.save()
            messages.success(request, f'Tasa actualizada a {obj.tasa_interes}%')
            return redirect('prestamos:configuracion')
    else:
        form = ConfiguracionForm(instance=config)
    return render(request, 'prestamos/configuracion.html', {'form': form, 'config': config})


@login_required
def prestamos_vencidos(request):
    hoy = timezone.now().date()
    cuotas = Cuota.objects.filter(
        estado='pendiente', fecha_vencimiento__lt=hoy
    ).select_related('prestamo__cliente').order_by('fecha_vencimiento')
    return render(request, 'prestamos/vencidos.html', {'cuotas_vencidas': cuotas})