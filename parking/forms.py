from django import forms
from .models import ParkingSpot, Tariff

class VehicleEntryForm(forms.Form):
    PLATE_LETTERS = [
        ('ب', 'ب'), ('ج', 'ج'), ('د', 'د'), ('س', 'س'), ('ص', 'ص'),
        ('ط', 'ط'), ('ق', 'ق'), ('ل', 'ل'), ('م', 'م'), ('ن', 'ن'),
        ('و', 'و'), ('ه', 'ه'), ('ی', 'ی'), ('الف', 'الف'), ('ت', 'ت'),
        ('پ', 'پ'), ('ث', 'ث'), ('چ', 'چ'), ('ح', 'ح'), ('خ', 'خ'),
        ('ذ', 'ذ'), ('ر', 'ر'), ('ز', 'ز'), ('ژ', 'ژ'), ('ش', 'ش'),
        ('ض', 'ض'), ('ظ', 'ظ'), ('ع', 'ع'), ('غ', 'غ'), ('ف', 'ف'),
        ('ک', 'ک'), ('گ', 'گ'), ('D', 'D (دیپلمات)'), ('S', 'S (سرویس)'),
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
            'first_hour_rate': forms.NumberInput(attrs={'step': '0.01'}),
            'extra_hour_rate': forms.NumberInput(attrs={'step': '0.01'}),
            'daily_rate': forms.NumberInput(attrs={'step': '0.01'}),
        }