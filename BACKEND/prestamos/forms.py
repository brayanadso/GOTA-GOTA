from django import forms
from .models import Prestamo, ConfiguracionGlobal
from clientes.models import Cliente

INPUT  = 'w-full px-4 py-3 border-2 border-gray-200 rounded-xl focus:outline-none focus:border-blue-500 text-gray-800 text-sm'
SELECT = 'w-full px-4 py-3 border-2 border-gray-200 rounded-xl focus:outline-none focus:border-blue-500 text-gray-800 text-sm bg-white'

class PrestamoForm(forms.ModelForm):
    class Meta:
        model = Prestamo
        fields = ['cliente', 'monto_capital', 'tasa_interes', 'frecuencia_pago', 'num_cuotas', 'fecha_inicio', 'notas']
        widgets = {
            'cliente':        forms.Select(attrs={'class': SELECT}),
            'monto_capital':  forms.NumberInput(attrs={'class': INPUT, 'placeholder': '0.00', 'step': '0.01'}),
            'tasa_interes':   forms.NumberInput(attrs={'class': INPUT, 'step': '0.01'}),
            'frecuencia_pago':forms.Select(attrs={'class': SELECT}),
            'num_cuotas':     forms.NumberInput(attrs={'class': INPUT, 'min': '1', 'placeholder': 'Ej: 12'}),
            'fecha_inicio':   forms.DateInput(attrs={'class': INPUT, 'type': 'date'}),
            'notas':          forms.Textarea(attrs={'class': INPUT, 'rows': 2, 'placeholder': 'Notas opcionales...'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['cliente'].queryset = Cliente.objects.filter(activo=True).order_by('apellido')
        self.fields['notas'].required = False
        if not self.instance.pk:
            self.fields['tasa_interes'].initial = ConfiguracionGlobal.get_tasa()


class ConfiguracionForm(forms.ModelForm):
    class Meta:
        model = ConfiguracionGlobal
        fields = ['tasa_interes']
        widgets = {
            'tasa_interes': forms.NumberInput(attrs={'class': INPUT, 'step': '0.01', 'min': '0', 'max': '100'})
        }
        labels = {'tasa_interes': 'Tasa de Interés (%)'}