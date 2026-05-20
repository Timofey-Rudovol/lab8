from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Profile, SensorReading


class SignUpForm(UserCreationForm):
    first_name = forms.CharField(label='Имя', max_length=150, required=False)
    last_name = forms.CharField(label='Фамилия', max_length=150, required=False)
    email = forms.EmailField(label='Email', required=True)

    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            Profile.objects.get_or_create(user=user, defaults={'role': Profile.ROLE_OPERATOR})
        return user


class SensorReadingForm(forms.ModelForm):
    class Meta:
        model = SensorReading
        fields = (
            'reading_number',
            'machine',
            'captured_at',
            'vibration_frequency_hz',
            'power_consumption_kw',
            'temperature_main_c',
            'temperature_aux_c',
            'comment',
        )
        widgets = {
            'captured_at': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['captured_at'].input_formats = ['%Y-%m-%dT%H:%M']
