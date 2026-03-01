from django import forms
from .models import Cliente

INPUT = 'w-full px-4 py-3 border-2 border-gray-200 rounded-xl focus:outline-none focus:border-blue-500 text-gray-800 text-sm'
TEXTAREA = 'w-full px-4 py-3 border-2 border-gray-200 rounded-xl focus:outline-none focus:border-blue-500 text-gray-800 text-sm'

class ClienteForm(forms.ModelForm):
    class Meta:
        model = Cliente
        fields = ['nombre', 'apellido', 'cedula', 'telefono', 'email', 'direccion', 'foto']
        widgets = {
            'nombre':    forms.TextInput(attrs={'class': INPUT, 'placeholder': 'Nombre'}),
            'apellido':  forms.TextInput(attrs={'class': INPUT, 'placeholder': 'Apellido'}),
            'cedula':    forms.TextInput(attrs={'class': INPUT, 'placeholder': 'Ej: 1234567890'}),
            'telefono':  forms.TextInput(attrs={'class': INPUT, 'placeholder': '310...', 'type': 'tel'}),
            'email':     forms.EmailInput(attrs={'class': INPUT, 'placeholder': 'correo@email.com'}),
            'direccion': forms.Textarea(attrs={'class': TEXTAREA, 'rows': 2, 'placeholder': 'Dirección'}),
            'foto':      forms.FileInput(attrs={'class': 'hidden', 'accept': 'image/*', 'capture': 'user'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['email'].required = False
        self.fields['direccion'].required = False
        self.fields['foto'].required = False