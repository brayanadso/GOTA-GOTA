from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.utils import timezone
from prestamos.models import Prestamo, Cuota
from clientes.models import Cliente
from pagos.models import Pago


@login_required
def dashboard(request):
    hoy = timezone.now().date()
    prestamos_activos = Prestamo.objects.filter(estado='activo')

    stats = {
        'clientes_activos': Cliente.objects.filter(activo=True).count(),
        'prestamos_activos': prestamos_activos.count(),
        'prestamos_pagados': Prestamo.objects.filter(estado='pagado').count(),
        'total_prestado': Prestamo.objects.aggregate(t=Sum('monto_capital'))['t'] or 0,
        'total_pendiente': sum(p.saldo_pendiente for p in prestamos_activos),
        'pagos_hoy': Pago.objects.filter(fecha_pago=hoy, estado='confirmado').aggregate(t=Sum('monto'))['t'] or 0,
    }

    cuotas_vencidas = Cuota.objects.filter(
        estado__in=['pendiente', 'vencida'], fecha_vencimiento__lt=hoy
    ).select_related('prestamo__cliente').order_by('fecha_vencimiento')[:10]

    pagos_hoy = Pago.objects.filter(
        fecha_pago=hoy, estado='confirmado'
    ).select_related('prestamo__cliente').order_by('-creado_en')[:10]

    proximas_cuotas = Cuota.objects.filter(
        estado='pendiente',
        fecha_vencimiento__gte=hoy,
        fecha_vencimiento__lte=hoy + timezone.timedelta(days=3)
    ).select_related('prestamo__cliente').order_by('fecha_vencimiento')[:10]

    return render(request, 'reportes/dashboard.html', {
        'stats': stats,
        'cuotas_vencidas': cuotas_vencidas,
        'pagos_hoy': pagos_hoy,
        'proximas_cuotas': proximas_cuotas,
        'hoy': hoy,
    })


@login_required
def reporte_prestamos(request):
    estado = request.GET.get('estado', '')
    prestamos = Prestamo.objects.select_related('cliente').order_by('-creado_en')
    if estado:
        prestamos = prestamos.filter(estado=estado)
    totales = {
        'capital': prestamos.aggregate(Sum('monto_capital'))['monto_capital__sum'] or 0,
        'total':   prestamos.aggregate(Sum('monto_total'))['monto_total__sum'] or 0,
    }
    return render(request, 'reportes/prestamos.html', {
        'prestamos': prestamos, 'totales': totales, 'estado_sel': estado
    })


@login_required
def calculadora(request):
    return render(request, 'calculadora/calculadora.html')