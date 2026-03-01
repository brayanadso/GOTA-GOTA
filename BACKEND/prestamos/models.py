from django.db import models
from django.contrib.auth.models import User
from clientes.models import Cliente
from decimal import Decimal


class ConfiguracionGlobal(models.Model):
    tasa_interes = models.DecimalField(max_digits=5, decimal_places=2, default=20.00)
    actualizado_por = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Configuración Global"

    def __str__(self):
        return f"Tasa de interés: {self.tasa_interes}%"

    @classmethod
    def get_tasa(cls):
        config, _ = cls.objects.get_or_create(id=1, defaults={"tasa_interes": Decimal("20.00")})
        return config.tasa_interes


class Prestamo(models.Model):
    TIPO_FRECUENCIA = [
        ('diario', 'Diario'),
        ('semanal', 'Semanal'),
        ('quincenal', 'Quincenal'),
        ('mensual', 'Mensual'),
    ]
    ESTADO = [
        ('activo', 'Activo'),
        ('pagado', 'Pagado'),
        ('vencido', 'Vencido'),
        ('cancelado', 'Cancelado'),
    ]

    cliente = models.ForeignKey(Cliente, on_delete=models.PROTECT, related_name='prestamos')
    monto_capital = models.DecimalField(max_digits=12, decimal_places=2)
    tasa_interes = models.DecimalField(max_digits=5, decimal_places=2)
    monto_interes = models.DecimalField(max_digits=12, decimal_places=2, editable=False, default=0)
    monto_total = models.DecimalField(max_digits=12, decimal_places=2, editable=False, default=0)
    frecuencia_pago = models.CharField(max_length=20, choices=TIPO_FRECUENCIA)
    num_cuotas = models.PositiveIntegerField()
    valor_cuota = models.DecimalField(max_digits=12, decimal_places=2, editable=False, default=0)
    fecha_inicio = models.DateField()
    fecha_fin = models.DateField(editable=False, null=True)
    estado = models.CharField(max_length=20, choices=ESTADO, default='activo')
    notas = models.TextField(blank=True)
    creado_por = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='prestamos_creados')
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Préstamo"
        ordering = ['-creado_en']

    def save(self, *args, **kwargs):
        from datetime import timedelta
        from dateutil.relativedelta import relativedelta

        if not self.tasa_interes:
            self.tasa_interes = ConfiguracionGlobal.get_tasa()

        self.monto_interes = self.monto_capital * (self.tasa_interes / Decimal('100'))
        self.monto_total = self.monto_capital + self.monto_interes
        self.valor_cuota = (self.monto_total / self.num_cuotas).quantize(Decimal('0.01'))

        if self.frecuencia_pago == 'diario':
            self.fecha_fin = self.fecha_inicio + timedelta(days=self.num_cuotas)
        elif self.frecuencia_pago == 'semanal':
            self.fecha_fin = self.fecha_inicio + timedelta(weeks=self.num_cuotas)
        elif self.frecuencia_pago == 'quincenal':
            self.fecha_fin = self.fecha_inicio + timedelta(days=15 * self.num_cuotas)
        elif self.frecuencia_pago == 'mensual':
            self.fecha_fin = self.fecha_inicio + relativedelta(months=self.num_cuotas)

        is_new = self.pk is None
        super().save(*args, **kwargs)

        if is_new:
            self._generar_cuotas()

    def _generar_cuotas(self):
        from datetime import timedelta
        from dateutil.relativedelta import relativedelta

        for i in range(1, self.num_cuotas + 1):
            if self.frecuencia_pago == 'diario':
                fecha = self.fecha_inicio + timedelta(days=i)
            elif self.frecuencia_pago == 'semanal':
                fecha = self.fecha_inicio + timedelta(weeks=i)
            elif self.frecuencia_pago == 'quincenal':
                fecha = self.fecha_inicio + timedelta(days=15 * i)
            elif self.frecuencia_pago == 'mensual':
                fecha = self.fecha_inicio + relativedelta(months=i)

            Cuota.objects.create(prestamo=self, numero=i, fecha_vencimiento=fecha, monto=self.valor_cuota)

    @property
    def total_pagado(self):
        return sum(p.monto for p in self.pagos.filter(estado='confirmado'))

    @property
    def saldo_pendiente(self):
        return self.monto_total - self.total_pagado

    @property
    def cuotas_pagadas(self):
        return self.cuotas.filter(estado='pagada').count()

    @property
    def cuotas_vencidas(self):
        from django.utils import timezone
        return self.cuotas.filter(estado='pendiente', fecha_vencimiento__lt=timezone.now().date()).count()

    @property
    def porcentaje_pagado(self):
        if self.monto_total == 0:
            return 0
        return int((self.total_pagado / self.monto_total) * 100)

    def __str__(self):
        return f"Préstamo #{self.pk} - {self.cliente}"


class Cuota(models.Model):
    ESTADO = [
        ('pendiente', 'Pendiente'),
        ('pagada', 'Pagada'),
        ('vencida', 'Vencida'),
    ]
    prestamo = models.ForeignKey(Prestamo, on_delete=models.CASCADE, related_name='cuotas')
    numero = models.PositiveIntegerField()
    fecha_vencimiento = models.DateField()
    monto = models.DecimalField(max_digits=12, decimal_places=2)
    estado = models.CharField(max_length=20, choices=ESTADO, default='pendiente')

    class Meta:
        ordering = ['numero']

    def __str__(self):
        return f"Cuota {self.numero} - Préstamo #{self.prestamo_id}"