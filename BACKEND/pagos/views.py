from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import Pago
from .forms import PagoForm
from prestamos.models import Prestamo, Cuota


@login_required
def registrar_pago(request, prestamo_pk):
    prestamo = get_object_or_404(Prestamo, pk=prestamo_pk, estado='activo')
    proxima_cuota = prestamo.cuotas.filter(estado__in=['pendiente', 'vencida']).order_by('numero').first()

    if request.method == 'POST':
        form = PagoForm(request.POST, request.FILES, prestamo=prestamo)
        if form.is_valid():
            pago = form.save(commit=False)
            pago.prestamo = prestamo
            pago.registrado_por = request.user
            pago.save()
            messages.success(request, f'Pago de ${pago.monto} registrado exitosamente.')
            return redirect('prestamos:detalle', pk=prestamo.pk)
    else:
        initial = {
            'monto': proxima_cuota.monto if proxima_cuota else prestamo.valor_cuota,
            'fecha_pago': timezone.now().date(),
            'cuota': proxima_cuota,
        }
        form = PagoForm(initial=initial, prestamo=prestamo)

    return render(request, 'pagos/form.html', {
        'form': form, 'prestamo': prestamo, 'proxima_cuota': proxima_cuota
    })


@login_required
def historial_pagos(request, prestamo_pk):
    prestamo = get_object_or_404(Prestamo, pk=prestamo_pk)
    pagos = prestamo.pagos.all().order_by('-fecha_pago')
    return render(request, 'pagos/historial.html', {'prestamo': prestamo, 'pagos': pagos})