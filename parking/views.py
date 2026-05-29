# parking_management/parking/views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login
from django.contrib import messages
from django.http import HttpResponse
import math
from django.utils import timezone
from .models import ParkingRecord
from django.http import JsonResponse

def redirect_based_on_role(user):
    """
    کاربر را بر اساس نقش او به داشبورد مربوطه هدایت می‌کند.
    """
    if user.is_superuser or user.role == 'Admin':
        return redirect('/admin/')
    elif user.role == 'Owner':
        return redirect('owner_dashboard')
    elif user.role == 'Manager':
        return redirect('manager_dashboard')
    elif user.role == 'Operator':
        return redirect('operator_dashboard')
    else:
        return redirect('home')

def log_in(request):
    """
    صفحه لاگین و پردازش فرم ورود کاربران.
    """
    if request.user.is_authenticated:
        return redirect_based_on_role(request.user)

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        if not username or not password:
            messages.error(request, 'نام کاربری و رمز عبور الزامی است.')
            return render(request, "parking/login.html")

        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            if user.role == 'Admin' or user.is_superuser:
                messages.error(request, 'کاربران ادمین باید از صفحه ورود ادمین وارد شوند.')
                return render(request, "parking/login.html")
            
            login(request, user)
            return redirect_based_on_role(user)
        else:
            messages.error(request, 'نام کاربری یا رمز عبور اشتباه است.')
            
    return render(request, "parking/login.html")


def home(request):
    return HttpResponse("<h1>صفحه اصلی</h1><p>کاربر لاگین نکرده است.</p>")

def owner_dashboard(request):

    return HttpResponse(f"<h1>داشبورد مالک</h1><p>خوش آمدید {request.user.username}</p>")

def manager_dashboard(request):
  
    return HttpResponse(f"<h1>داشبورد مدیر</h1><p>خوش آمدید {request.user.username}</p>")

def operator_dashboard(request):
    return render(request, 'parking/operator/dashboard.html')

def operator_exit_search(request):
    plate = request.GET.get('plate', '').strip()
    city_code = request.GET.get('city_code', '').strip()
    
    records = None
    searched = False
    
    if plate or city_code:
        searched = True
        records = ParkingRecord.objects.filter(exit_time__isnull=True)
        
        if plate:
            records = records.filter(vehicle__plate_number__icontains=plate)
        if city_code:
            records = records.filter(vehicle__plate_number__icontains=city_code)
            
    return render(request, 'parking/operator/exit_search.html', {
        'records': records, 
        'plate': plate,
        'city_code': city_code,
        'searched': searched
    })



def operator_exit_checkout(request, record_id):
    record = get_object_or_404(ParkingRecord, id=record_id, exit_time__isnull=True)
    
    now = timezone.localtime(timezone.now()) 
    entry = timezone.localtime(record.entry_time)
    
    duration = now - entry
    total_seconds = int(duration.total_seconds())
    
    display_hours = total_seconds // 3600
    display_minutes = (total_seconds % 3600) // 60
    
    billing_hours = max(1, math.ceil(total_seconds / 3600))
    fee = billing_hours * 100000 
    
    if request.method == 'POST': 
        #record.exit_time = now
        #record.total_duration = float(billing_hours)
        #record.fee = float(fee)
        #record.operator = request.user
        #record.save()
        
        #if record.parking_spot:
         #   spot = record.parking_spot
         #  spot.is_occupied = False
         #   spot.save(update_fields=['is_occupied'])

        return JsonResponse({
            "ok": True,
            "message": f"خروج خودرو {record.vehicle.plate_number} با موفقیت در سیستم  ثبت شد.",
            "fee": fee,
        })
        
    return render(request, 'parking/operator/exit_checkout.html', {
        'record': record, 
        'hours': display_hours,  
        'minutes': display_minutes, 
        'fee': fee,                 
        'exit_time': now
    })
