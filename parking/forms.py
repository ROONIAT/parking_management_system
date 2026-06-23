from django import forms
from .models import ParkingSpot, Tariff, Shift, User
from django.utils import timezone

class VehicleEntryForm(forms.Form):
    PLATE_LETTERS = [
    ('الف', 'الف'),
    ('ب', 'ب'),
    ('پ', 'پ'),
    ('ت', 'ت'),
    ('ث', 'ث'),
    ('ج', 'ج'),
    ('چ', 'چ'),
    ('ح', 'ح'),
    ('خ', 'خ'),
    ('د', 'د'),
    ('ذ', 'ذ'),
    ('ر', 'ر'),
    ('ز', 'ز'),
    ('ژ', 'ژ'),
    ('س', 'س'),
    ('ش', 'ش'),
    ('ص', 'ص'),
    ('ض', 'ض'),
    ('ط', 'ط'),
    ('ظ', 'ظ'),
    ('ع', 'ع'),
    ('غ', 'غ'),
    ('ف', 'ف'),
    ('ق', 'ق'),
    ('ک', 'ک'),
    ('گ', 'گ'),
    ('ل', 'ل'),
    ('م', 'م'),
    ('ن', 'ن'),
    ('و', 'و'),
    ('ه', 'ه'),
    ('ی', 'ی'),
    ('D', 'D (دیپلمات)'),
    ('S', 'S (سرویس)'),
    ]


    plate_two = forms.CharField(
        max_length=2, 
        widget=forms.TextInput(attrs={'class': 'plate-input-num', 'placeholder': '12', 'pattern': '[0-9]*'})
    )
    
    plate_letter = forms.ChoiceField(
        choices=PLATE_LETTERS,
        widget=forms.Select(attrs={'class': 'plate-input-select-letter'})
    )
    
    plate_three = forms.CharField(
        max_length=3, 
        widget=forms.TextInput(attrs={'class': 'plate-input-num-long', 'placeholder': '345', 'pattern': '[0-9]*'})
    )
    
    plate_city = forms.CharField(
        max_length=2, 
        widget=forms.TextInput(attrs={'class': 'plate-input-num-city', 'placeholder': '68', 'pattern': '[0-9]*'})
    )
    
    vehicle_type = forms.ChoiceField(
        choices=[('Car', 'سواری'), ('Motorcycle', 'موتورسیکلت')],
        label="نوع وسیله",
        initial='Car',
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    car_model = forms.CharField(
        label="مدل", 
        required=False, 
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'مثلاً پژو ۲۰۶'})
    )
    
    car_color = forms.CharField(
        label="رنگ", 
        required=False, 
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'مثلاً سفید'})
    )
    
    driver_phone = forms.CharField(
        label="شماره راننده",
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control', 
            'placeholder': 'مثلاً ۰۹۱۲۳۴۵۶۷۸۹',
            'pattern': '[0-9]*'
        })
    )

    parking_spot = forms.ModelChoiceField(
        queryset=ParkingSpot.objects.filter(is_free=True),
        label="انتخاب جای پارک",
        empty_label="انتخاب کنید...",
        widget=forms.Select(attrs={'class': 'form-control'})
    )



class TariffForm(forms.ModelForm):
    class Meta:
        model = Tariff
        fields = ['first_hour_rate', 'extra_hour_rate', 'daily_rate']
        widgets = {
            'first_hour_rate': forms.NumberInput(attrs={'step': '1000', 'min': '0'}),
            'extra_hour_rate': forms.NumberInput(attrs={'step': '1000', 'min': '0'}),
            'daily_rate': forms.NumberInput(attrs={'step': '1000', 'min': '0'}),
        }

class ShiftForm(forms.ModelForm):
    class Meta:
        model = Shift
        fields = ['operator', 'start_time', 'end_time']
        widgets = {
            'start_time': forms.DateTimeInput(attrs={
                'type': 'datetime-local',
                'class': 'form-control'
            }),
            'end_time': forms.DateTimeInput(attrs={
                'type': 'datetime-local',
                'class': 'form-control'
            }),
            'operator': forms.Select(attrs={
                'class': 'form-select'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['operator'].queryset = User.objects.filter(
        role='Operator',
         is_active=True).order_by('last_name', 'first_name')
        self.fields['operator'].label = 'اپراتور'
        self.fields['start_time'].label = 'زمان شروع'
        self.fields['end_time'].label = 'زمان پایان'

        if self.instance and self.instance.pk:
            self.fields['start_time'].initial = timezone.localtime(
                self.instance.start_time
            ).strftime('%Y-%m-%dT%H:%M')

            self.fields['end_time'].initial = timezone.localtime(
                self.instance.end_time
            ).strftime('%Y-%m-%dT%H:%M')