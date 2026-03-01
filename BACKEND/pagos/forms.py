from django import forms
from .models import Pago
from prestamos.models import Cuota

INPUT  = 'w-full px-4 py-3 border-2 border-gray-200 rounded-xl focus:outline-none focus:border-blue-500 text-gray-800 text-sm'
SELECT = 'w-full px-4 py-3 border-2 border-gray-200 rounded-xl focus:outline-none focus:border-blue-500 text-gray-800 text-sm bg-white'

class PagoForm(forms.ModelForm):
    class Meta:
        model = Pago
        fields = ['cuota', 'monto', 'fecha_pago', 'metodo_pago', 'comprobante', 'notas']
        widgets = {
            'cuota':       forms.Select(attrs={'class': SELECT}),
            'monto':       forms.NumberInput(attrs={'class': INPUT, 'step': '0.01'}),
            'fecha_pago':  forms.DateInput(attrs={'class': INPUT, 'type': 'date'}),
            'metodo_pago': forms.Select(attrs={'class': SELECT}),
            'comprobante': forms.FileInput(attrs={'class': INPUT, 'accept': 'image/*'}),
            'notas':       forms.Textarea(attrs={'class': INPUT, 'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        prestamo = kwargs.pop('prestamo', None)
        super().__init__(*args, **kwargs)
        if prestamo:
            self.fields['cuota'].queryset = Cuota.objects.filter(
                prestamo=prestamo, estado__in=['pendiente', 'vencida']
            ).order_by('numero')
        self.fields['comprobante'].required = False
        self.fields['notas'].required = False
        self.fields['cuota'].required = False