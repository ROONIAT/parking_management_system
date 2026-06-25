from django import template
import jdatetime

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
        if hasattr(value, 'date'):
            value = value.date()
        jalali_date = jdatetime.date.fromgregorian(date=value)
        return jalali_date.strftime('%Y/%m/%d')
    except:
        return value

@register.filter
def to_jalali_full(value):
    if not value: return ""
    return jdatetime.datetime.fromgregorian(datetime=value).strftime('%H:%M')

@register.filter
def to_jalali_month_name(value):
    if not value:
        return ""
    if isinstance(value, str):
        return value
    
    jd = jdatetime.datetime.fromgregorian(datetime=value)

    months = ["فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور", 
              "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند"]
    return f"{months[jd.month-1]} {jd.year}"
