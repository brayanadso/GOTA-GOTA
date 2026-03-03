from django.db import models
from django.contrib.auth.models import User
from prestamos.models import Prestamo, Cuota



class Pago(models.Model):
    ESTADO = [('confirmado', 'Confirmado'), ('anulado', 'Anulado')]
    METODO = [
        ('efectivo', 'Efectivo'),
        ('transferencia', 'Transferencia'),
        ('nequi', 'Nequi'),
        ('daviplata', 'Daviplata'),
        ('otro', 'Otro'),
    ]
    prestamo = models.ForeignKey(Prestamo, on_delete=models.PROTECT, related_name='pagos')
    cuota = models.ForeignKey(Cuota, on_delete=models.SET_NULL, null=True, blank=True, related_name='pagos')
    monto = models.DecimalField(max_digits=12, decimal_places=2)
    fecha_pago = models.DateField()
    metodo_pago = models.CharField(max_length=20, choices=METODO, default='efectivo')
    estado = models.CharField(max_length=20, choices=ESTADO, default='confirmado')
    comprobante = models.ImageField(upload_to='comprobantes/', blank=True, null=True)
    notas = models.TextField(blank=True)
    registrado_por = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Pago"
        ordering = ['-fecha_pago']

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.cuota and self.estado == 'confirmado':
            self.cuota.estado = 'pagada'
            self.cuota.save()
        prestamo = self.prestamo
        if prestamo.saldo_pendiente <= 0:
            prestamo.estado = 'pagado'
            prestamo.save()

    def __str__(self):
        return f"Pago ${self.monto} - {self.fecha_pago}"