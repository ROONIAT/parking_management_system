from django import template
import jdatetime
from django.utils import timezone

register = template.Library()

@register.filter(name='to_fa_digits')
def to_fa_digits(value):
    if value is None: return ""
    convertor = {'0':'۰', '1':'۱', '2':'۲', '3':'۳', '4':'۴', '5':'۵', '6':'۶', '7':'۷', '8':'۸', '9':'۹'}
    value = str(value)
    for en, fa in convertor.items():
        value = value.replace(en, fa)
    return value

@register.filter(name='to_jalali')
def to_jalali(value):
    if not value: return ""
    try:

        if hasattr(value, 'hour'):
            value = timezone.localtime(value)
            
        if hasattr(value, 'date'):
            value = value.date()
        jalali_date = jdatetime.date.fromgregorian(date=value)
        return jalali_date.strftime('%Y/%m/%d')
    except:
        return value

@register.filter
def to_jalali_full(value):
    if not value: return ""

    local_dt = timezone.localtime(value)
    return jdatetime.datetime.fromgregorian(datetime=local_dt).strftime('%H:%M')

@register.filter
def to_jalali_month_name(value):
    if not value:
        return ""
    if isinstance(value, str):
        return value
    
    local_dt = timezone.localtime(value)
    jd = jdatetime.datetime.fromgregorian(datetime=local_dt)

    months = ["فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور", 
              "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند"]
    return f"{months[jd.month-1]} {jd.year}"


@register.filter(name='to_jalali_datetime')
def to_jalali_datetime(value):
    if not value: 
        return ""
    try:
        if timezone.is_aware(value):
            value = timezone.localtime(value)
        
        jd = jdatetime.datetime.fromgregorian(datetime=value)
        return jd.strftime('%Y/%m/%d %H:%M')
    except Exception:
        return value
