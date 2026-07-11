from django import forms
from .models import ParkingSpot, Tariff, Shift, User
from django.utils import timezone
import jdatetime
from django.core.exceptions import ValidationError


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
        widget=forms.TextInput(attrs={'class': 'plate-input-num', 'placeholder': '۱۲', 'pattern': '[0-9]*'})
    )
    
    plate_letter = forms.ChoiceField(
        choices=PLATE_LETTERS,
        widget=forms.Select(attrs={'class': 'plate-input-select-letter'})
    )
    
    plate_three = forms.CharField(
        max_length=3, 
        widget=forms.TextInput(attrs={'class': 'plate-input-num-long', 'placeholder': '۳۴۵', 'pattern': '[0-9]*'})
    )
    
    plate_city = forms.CharField(
        max_length=2, 
        widget=forms.TextInput(attrs={'class': 'plate-input-num-city', 'placeholder': '۶۸', 'pattern': '[0-9]*'})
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

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['parking_spot'].widget.choices = [
            (s.id, f"{s.spot_number} ({'سواری' if s.allowed_type == 'Car' else 'موتور'})") 
            for s in ParkingSpot.objects.filter(is_free=True)
        ]

        self.fields['parking_spot'].widget.create_option = self.create_custom_option

    def create_custom_option(self, name, value, label, selected, index, subindex=None, attrs=None):
        option = forms.Select().create_option(name, value, label, selected, index, subindex, attrs)
        if value:
            spot = ParkingSpot.objects.get(id=value)
            option['attrs']['data-type'] = spot.allowed_type
        return option



class TariffForm(forms.ModelForm):
    class Meta:
        model = Tariff
        fields = ['first_hour_rate', 'extra_hour_rate', 'daily_rate']
        widgets = {
            'first_hour_rate': forms.NumberInput(attrs={'step': '1000', 'min': '0'}),
            'extra_hour_rate': forms.NumberInput(attrs={'step': '1000', 'min': '0'}),
            'daily_rate': forms.NumberInput(attrs={'step': '1000', 'min': '0'}),
        }

def fa_to_en_digits(text):
    if not text:
        return ""
    fa_digits = '۰۱۲۳۴۵۶۷۸۹'
    ar_digits = '٠١٢٣٤٥٦٧٨٩'
    en_digits = '0123456789'
    translation_table = str.maketrans(fa_digits + ar_digits, en_digits + en_digits)
    return text.translate(translation_table)


class ShiftForm(forms.ModelForm):
    start_time = forms.CharField(
        widget=forms.TextInput(attrs={
            "class": "form-control jalali-datetime",
            "autocomplete": "off",
        })
    )

    end_time = forms.CharField(
        widget=forms.TextInput(attrs={
            "class": "form-control jalali-datetime",
            "autocomplete": "off",
        })
    )

    class Meta:
        model = Shift
        fields = ["operator", "start_time", "end_time"]
        widgets = {
            "operator": forms.Select(attrs={
                "class": "form-select"
            })
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["operator"].queryset = User.objects.filter(
            role="Operator",
            is_active=True
        ).order_by("last_name", "first_name")

        if self.instance.pk:
            start = timezone.localtime(self.instance.start_time)
            end = timezone.localtime(self.instance.end_time)

            self.initial["start_time"] = (
                jdatetime.datetime.fromgregorian(datetime=start)
                .strftime("%Y/%m/%d %H:%M")
            )

            self.initial["end_time"] = (
                jdatetime.datetime.fromgregorian(datetime=end)
                .strftime("%Y/%m/%d %H:%M")
            )

    def jalali_to_gregorian(self, value):
        if not value:
            return None
        
        clean_value = fa_to_en_digits(value.strip())

        try:
            date_part, time_part = clean_value.split()
            y, m, d = map(int, date_part.split("/"))
            hh, mm = map(int, time_part.split(":"))

            g = jdatetime.datetime(y, m, d, hh, mm).togregorian()
            return timezone.make_aware(g)
        except Exception:
            raise ValidationError("فرمت تاریخ یا ساعت صحیح نیست.")

    def clean_start_time(self):
        data = self.cleaned_data.get("start_time")
        parsed_date = self.jalali_to_gregorian(data)
        if not parsed_date:
            raise ValidationError("تاریخ شروع اجباری است.")
        return parsed_date

    def clean_end_time(self):
        data = self.cleaned_data.get("end_time")
        parsed_date = self.jalali_to_gregorian(data)
        if not parsed_date:
            raise ValidationError("تاریخ پایان اجباری است.")
        return parsed_date

class CopyShiftDayForm(forms.Form):
    source_date = forms.CharField(
        widget=forms.TextInput(attrs={
            "class": "form-control jalali-datepicker",
            "autocomplete": "off",
            "placeholder": "تاریخ مبدا"
        })
    )
    target_date = forms.CharField(
        widget=forms.TextInput(attrs={
            "class": "form-control jalali-datepicker",
            "autocomplete": "off",
            "placeholder": "تاریخ مقصد"
        })
    )

    def jalali_to_gregorian_date(self, value):
        if not value:
            raise ValidationError("تاریخ اجباری است.")
        clean_value = fa_to_en_digits(value.strip())
        try:
            y, m, d = map(int, clean_value.split("/"))
            return jdatetime.date(y, m, d).togregorian()
        except Exception:
            raise ValidationError("فرمت تاریخ صحیح نیست.")

    def clean_source_date(self):
        return self.jalali_to_gregorian_date(self.cleaned_data["source_date"])

    def clean_target_date(self):
        return self.jalali_to_gregorian_date(self.cleaned_data["target_date"])
