# parking_management/parking/views.py

from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib import messages
from django.http import HttpResponse
from django.utils import timezone
from .forms import VehicleEntryForm
from .models import Vehicle, ParkingRecord, ParkingSpot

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

def vehicle_entry(request):
    # لیست خودروهای حاضر برای نمایش در سمت چپ پنل
    active_records = ParkingRecord.objects.filter(exit_time__isnull=True).select_related(
        'vehicle', 'parking_spot'
    )

    if request.method == 'POST':
        form = VehicleEntryForm(request.POST)

        if form.is_valid():
            data = form.cleaned_data
            
            # ترکیب اجزای پلاک
            p2 = data['plate_two']
            pl = data['plate_letter']
            p3 = data['plate_three']
            pc = data['plate_city']
            full_plate = f"{p2}{pl}{p3}-{pc}"

            # بررسی تکراری نبودن ورود (اختیاری در مرحله فرانت)
            if ParkingRecord.objects.filter(vehicle__plate_number=full_plate, exit_time__isnull=True).exists():
                messages.error(request, "این خودرو در حال حاضر در پارکینگ موجود است.")
                return render(request, 'parking/operator/vehicle_entry.html', {'form': form, 'active_records': active_records})

            spot = data['parking_spot']

            # ثبت یا بروزرسانی خودرو
            vehicle, _ = Vehicle.objects.update_or_create(
                plate_number=full_plate,
                defaults={
                    'vehicle_type': data['vehicle_type'],
                    'model_name': data.get('car_model'),
                    'color': data.get('car_color'),
                }
            )

            # ثبت رکورد ورود
            ParkingRecord.objects.create(
                vehicle=vehicle,
                parking_spot=spot,
                operator=None, # چون هنوز سیستم لاگین ندارید، فعلاً None یا یک کاربر پیش‌فرض بگذارید
                entry_time=timezone.now()
            )

            # اشغال کردن جای پارک
            spot.is_free = False
            spot.save()

            messages.success(request, f"ورود خودرو {full_plate} با موفقیت ثبت شد.")
            return redirect('vehicle_entry') 

    else:
        # ساخت فرم خالی برای درخواست GET - حلال مشکل UnboundLocalError
        form = VehicleEntryForm()

    # ارسال متغیرها به تمپلیت
    context = {
        'form': form,
        'active_records': active_records
    }
    return render(request, 'parking/operator/vehicle_entry.html', context)