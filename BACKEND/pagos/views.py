from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import FileResponse, Http404
from prestamos.models import Prestamo
from .models import Pago
from .forms import PagoForm


@login_required
def registrar_pago(request, prestamo_pk):
    """
    Registrar un pago para un préstamo específico.
    """
    prestamo = get_object_or_404(Prestamo, pk=prestamo_pk)

    if request.method == "POST":
        form = PagoForm(
            request.POST,
            request.FILES,
            prestamo=prestamo
        )
        if form.is_valid():
            pago = form.save(commit=False)
            pago.prestamo = prestamo
            pago.registrado_por = request.user
            pago.save()

            messages.success(request, "Pago registrado correctamente.")
            return redirect("prestamos:detalle", pk=prestamo.pk)
    else:
        form = PagoForm(prestamo=prestamo)

    return render(request, "pagos/form.html", {
        "form": form,
        "prestamo": prestamo,
        "titulo": "Registrar Pago"
    })


@login_required
def historial_pagos(request, prestamo_pk):
    """
    Mostrar historial de pagos de un préstamo.
    """
    prestamo = get_object_or_404(Prestamo, pk=prestamo_pk)
    pagos = prestamo.pagos.all().order_by('-fecha_pago', '-creado_en')

    return render(request, "pagos/historial.html", {
        "prestamo": prestamo,
        "pagos": pagos
    })


@login_required
def comprobante_pago(request, pk):
    """
    Mostrar o descargar el comprobante de un pago.
    """
    pago = get_object_or_404(Pago, pk=pk)

    if not pago.comprobante:
        raise Http404("Este pago no tiene comprobante.")

    return FileResponse(
        pago.comprobante.open(),
        content_type='application/octet-stream'
    )