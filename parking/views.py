from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.http import HttpResponse, JsonResponse
from .forms import VehicleEntryForm, TariffForm
from .models import Vehicle, ParkingRecord, Tariff, Shift , ParkingSpot
import math
from django.utils import timezone
from django.db import transaction
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_POST
from django.db.models.functions import Cast
from django.db.models import IntegerField
import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from .forms import VehicleEntryForm, TariffForm, ShiftForm
from .models import Vehicle, ParkingRecord, Tariff, Shift
import math
from django.utils import timezone
from django.db import transaction
from django.contrib import messages
from django.db.models import Q, Sum, Count, F , Avg
from django.db.models.functions import TruncDate, TruncWeek, TruncMonth
from datetime import timedelta
from django.core.paginator import Paginator



def redirect_based_on_role(user):
    if user.role == 'Admin':
        return redirect('/admin/')
    elif user.role == 'Owner':
        return redirect('owner_dashboard')
    elif user.role == 'Manager':
        return redirect('manager_dashboard')
    elif user.role == 'Operator':
        return redirect('operator_dashboard')
    else:
        return redirect('login') 


def log_in(request):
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
            if user.is_superuser or user.role == 'Admin':
                messages.error(request, 'مدیران سیستم (Admin) باید از پنل مدیریت وارد شوند.')
                return render(request, "parking/login.html")
            
           
            login(request, user)
            
           
            if user.role == 'Operator':
                return redirect('operator_dashboard')
            elif user.role == 'Manager':
                return redirect('manager_dashboard')
            elif user.role == 'Owner':
                return redirect('owner_dashboard')
            else:
                messages.error(request, 'نقش کاربری شما در سیستم تعریف نشده است.')
                return redirect('login')
        else:
            messages.error(request, 'نام کاربری یا رمز عبور اشتباه است.')
            
    return render(request, "parking/login.html")


def logout_view(request):
    logout(request)
    return redirect('login')

def home(request):
    return HttpResponse("<h1>صفحه اصلی</h1><p>کاربر لاگین نکرده است.</p>")

def manager_dashboard(request):
    active_tariff = Tariff.objects.filter(is_active=True).first()

    today = timezone.localdate()

    today_shifts = Shift.objects.filter(
        start_time__date=today
    ).order_by('start_time')

    context = {
        'active_tariff': active_tariff,
        'today_shifts': today_shifts,
    }

    return render(request, 'parking/manager/dashboard.html', context)


def edit_tariff(request):
    active_tariff = Tariff.objects.filter(is_active=True).first()

    if request.method == "POST":
        form = TariffForm(request.POST)
        if form.is_valid():
            with transaction.atomic():

                Tariff.objects.filter(is_active=True).update(is_active=False)

                new_tariff = form.save(commit=False)
                new_tariff.changed_by = request.user
                new_tariff.is_active = True
                new_tariff.save()

            return redirect('edit_tariff')

    else:
        form = TariffForm(instance=active_tariff)

    return render(request, 'parking/manager/edit_tariff.html', {
        'form': form,
        'tariff': active_tariff
    })

def tariff_history(request):
    history = Tariff.objects.all()

    from_date = request.GET.get('from')
    to_date = request.GET.get('to')

    if from_date:
        history = history.filter(created_at__date__gte=from_date)

    if to_date:
        history = history.filter(created_at__date__lte=to_date)

    return render(request, 'parking/manager/tariff_history.html', {
        'history': history
    })

def manage_shifts(request):
    form = ShiftForm()

    if request.method == 'POST':
        form = ShiftForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, 'شیفت جدید با موفقیت ثبت شد.')
            return redirect('shifts')
        
        for field, errors in form.errors.items():
            for error in errors:
                messages.error(request, error)

    shifts = Shift.objects.select_related('operator').order_by('-start_time')

    search = request.GET.get('search', '').strip()
    status = request.GET.get('status', 'all')

    if search:
        shifts = shifts.filter(
            Q(operator__username__icontains=search) |
            Q(operator__first_name__icontains=search) |
            Q(operator__last_name__icontains=search)
        )

    shifts_list = list(shifts)

    if status != 'all':
        shifts_list = [
            shift for shift in shifts_list
            if shift.computed_status == status
        ]

    total_shifts = len(shifts_list)
    scheduled_count = sum(1 for shift in shifts_list if shift.get_status() == Shift.StatusChoices.SCHEDULED)
    active_count = sum(1 for shift in shifts_list if shift.get_status() == Shift.StatusChoices.ACTIVE)
    finished_count = sum(1 for shift in shifts_list if shift.get_status() == Shift.StatusChoices.FINISHED)

    context = {
        'form': form,
        'shifts': shifts_list,
        'total_shifts': total_shifts,
        'scheduled_count': scheduled_count,
        'active_count': active_count,
        'finished_count': finished_count,
        'search': search,
        'status': status,
    }

    return render(request, 'parking/manager/shifts.html', context)

def cancel_shift(request, shift_id):
    shift = get_object_or_404(Shift, id=shift_id)
    shift.is_cancelled = True
    shift.save()
    messages.warning(request, "شیفت کنسل شد.")
    return redirect('shifts')


def is_operator(user):
    return user.is_authenticated and user.role == 'Operator'

@login_required(login_url='login')
def operator_dashboard(request):
    if not is_operator(request.user):
        messages.error(request, "شما اجازه دسترسی به داشبورد اپراتور را ندارید. لطفاً با حساب کاربری مناسب وارد شوید.")
        return redirect('login')
    
    return render(request, 'parking/operator/dashboard.html')


def vehicle_entry(request):
    active_records = ParkingRecord.objects.filter(
        exit_time__isnull=True
    ).select_related('vehicle', 'parking_spot').order_by('-entry_time')

    if request.method == 'POST':
        form = VehicleEntryForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            
            plate_two = data['plate_two']
            plate_letter = data['plate_letter']
            plate_three = data['plate_three']
            plate_city = data['plate_city']
            full_plate = f"{plate_two}{plate_letter}{plate_three}-{plate_city}"

            is_currently_parked = ParkingRecord.objects.filter(
                vehicle__plate_number=full_plate, 
                exit_time__isnull=True
            ).exists()

            if is_currently_parked:
                
                messages.error(request, f"خطا: خودرو با پلاک {full_plate} در حال حاضر در پارکینگ حضور دارد و خارج نشده است!")
                
                return render(request, 'parking/operator/vehicle_entry.html', {
                    'form': form, 
                    'all_records': active_records 
                })

            spot = data['parking_spot']
            if not spot.is_free:
                messages.error(request, f"خطا: جای پارک {spot.number} قبلاً اشغال شده است!")
                return render(request, 'parking/operator/vehicle_entry.html', {
                    'form': form, 
                    'all_records': active_records
                })

            vehicle, _ = Vehicle.objects.update_or_create(
                plate_number=full_plate,
                defaults={
                    'vehicle_type': data['vehicle_type'],
                    'model_name': data.get('car_model'),
                    'color': data.get('car_color'),
                    'driver_phone': data.get('driver_phone'),
                }
            )

       
            ParkingRecord.objects.create(
                vehicle=vehicle,
                parking_spot=spot,
                operator=request.user,
                entry_time=timezone.now()
            )

            
            spot.is_free = False
            spot.save()

            messages.success(request, f"ورود خودرو با پلاک {full_plate} با موفقیت ثبت شد.")
            return redirect('vehicle_entry')

    else:
        form = VehicleEntryForm()

    return render(request, 'parking/operator/vehicle_entry.html', {
        'form': form, 
        'all_records': active_records 
    })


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

def operator_spots(request):
    return render(request, "parking/operator/spots.html")

def operator_traffic_history(request):
    
    history = ParkingRecord.objects.all().select_related("vehicle", "operator").order_by("-entry_time")
    
    plate_number = request.GET.get("plate_number")
    if plate_number:
        history = history.filter(vehicle__plate_number__icontains=plate_number)

    return render(request, "parking/operator/traffic_history.html", {
        "history": history,
    })


def owner_dashboard(request):
    today = timezone.now().date()
    
    present_vehicles = ParkingRecord.objects.filter(exit_time__isnull=True).count()
    
    today_revenue = ParkingRecord.objects.filter(
        exit_time__date=today
    ).aggregate(total=Sum('fee'))['total'] or 0
    
    total_capacity = 100 
    occupancy_rate = (present_vehicles / total_capacity) * 100 if total_capacity > 0 else 0

    context = {
        'present_count': present_vehicles,
        'today_revenue': f"{today_revenue:,}",
        'occupancy_rate': int(occupancy_rate),
    }
    return render(request, 'parking/owner/dashboard.html', context)

def vehicle_traffic_report(request):

    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    vehicle_type_filter = request.GET.get('vehicle_type')

    rows_per_page = int(request.GET.get('rows', 10))

    traffics = ParkingRecord.objects.all().order_by('-entry_time')

    if date_from:
        traffics = traffics.filter(entry_time__date__gte=date_from)

    if date_to:
        traffics = traffics.filter(entry_time__date__lte=date_to)

    if vehicle_type_filter and vehicle_type_filter != 'all':
        v_type_map = {'car': 'Car', 'motorcycle': 'Motorcycle'}
        target_type = v_type_map.get(vehicle_type_filter)
        traffics = traffics.filter(vehicle__vehicle_type=target_type)

    total_count = traffics.count()
    car_count = traffics.filter(vehicle__vehicle_type='Car').count()
    motorcycle_count = traffics.filter(vehicle__vehicle_type='Motorcycle').count()

    if total_count > 0:
        car_percentage = round((car_count / total_count) * 100)
        motor_percentage = 100 - car_percentage
    else:
        car_percentage = 0
        motor_percentage = 0

    paginator = Paginator(traffics, rows_per_page)
    page_number = request.GET.get('page')
    traffics = paginator.get_page(page_number)

    context = {
        'traffics': traffics,
        'total_count': total_count,
        'car_count': car_count,
        'motorcycle_count': motorcycle_count,
        'car_percentage': car_percentage,
        'motor_percentage': motor_percentage,
        'date_from': date_from,
        'date_to': date_to,
        'vehicle_type_filter': vehicle_type_filter,
        'rows_per_page': rows_per_page
    }

    return render(request, 'parking/owner/vehicle_traffic_report.html', context)

def time_traffic_report(request):
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    group_by = request.GET.get('group_by', 'day') 

    records = ParkingRecord.objects.all()

    if start_date:
        records = records.filter(entry_time__date__gte=start_date)
    if end_date:
        records = records.filter(entry_time__date__lte=end_date)

    if group_by == 'week':
        trunc_func = TruncWeek('entry_time')
    elif group_by == 'month':
        trunc_func = TruncMonth('entry_time')
    else:
        trunc_func = TruncDate('entry_time')

    stats = (
        records.annotate(period=trunc_func)
        .values('period')
        .annotate(
            car_count=Count('id', filter=Q(vehicle__vehicle_type__iexact='Car')),
            motor_count=Count('id', filter=Q(vehicle__vehicle_type__iexact='Motorcycle')),
            total_count=Count('id'),
            total_revenue=Sum('fee'),
            avg_stay=Avg(F('exit_time') - F('entry_time'), filter=Q(exit_time__isnull=False))
        )
        .order_by('-period')
    )

    for stat in stats:
        if group_by == 'week':
            stat['end_period'] = stat['period'] + timedelta(days=6)
        if stat['avg_stay']:
            total_seconds = int(stat['avg_stay'].total_seconds())
            hours = total_seconds // 3600
            minutes = (total_seconds % 3600) // 60
            stat['avg_stay_display'] = f"{hours} ساعت و {minutes} دقیقه"
        else:
            stat['avg_stay_display'] = "-"

    labels = []
    chart_stats = list(reversed(stats))
    
    if group_by == 'day':
        labels = [s['period'].strftime("%Y-%m-%d") for s in chart_stats]

    elif group_by == 'week':
        for s in chart_stats:
            start_week = s['period']
            end_week = start_week + timedelta(days=6)
            labels.append(f"از {start_week.strftime('%m-%d')} تا {end_week.strftime('%m-%d')}")

    else:  # month
        labels = [s['period'].strftime("%Y-%m") for s in chart_stats]

    for stat in stats:
        if group_by == 'week':
            stat['end_period'] = stat['period'] + timedelta(days=6)

    paginator = Paginator(stats, 10) 
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'daily_stats': page_obj,
        'labels': json.dumps(labels),
        'car_data': json.dumps([s['car_count'] for s in chart_stats]),
        'motor_data': json.dumps([s['motor_count'] for s in chart_stats]),
        'start_date': start_date,
        'end_date': end_date,
        'group_by': group_by,
    }
    return render(request, 'parking/owner/time_traffic_report.html', context)

def revenue_report(request):
    return render(request, 'parking/owner/revenue_report.html')

def operator_report(request):
    return render(request, 'parking/owner/operator_report.html')

def occupancy_report(request):
    return render(request, 'parking/owner/occupancy_report.html')

def entry_exit_report(request):
    return render(request, 'parking/owner/entry_exit_report.html')


from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings


def contact_admin(request):
    if request.method == 'POST':
        full_name = request.POST.get('full_name')
        username = request.POST.get('username')
        user_email = request.POST.get('email')
        message_text = request.POST.get('message')

        subject = 'درخواست بازیابی رمز عبور / تماس با مدیر سامانه پارکینگ'
        message = f"""
        نام و نام خانوادگی: {full_name}
        نام کاربری: {username}
        ایمیل کاربر: {user_email}

متن پیام:
{message_text}
"""

        try:
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                ['admin@example.com'],  
                fail_silently=False,
            )
            messages.success(request, 'پیام شما با موفقیت برای ادمین ارسال شد.')
            return redirect('contact_admin')
        except Exception:
            messages.error(request, 'ارسال پیام با خطا مواجه شد. لطفاً دوباره تلاش کنید.')

    return render(request, 'parking/contact_admin.html')


def api_get_spots(request):
    spots = ParkingSpot.objects.annotate(
        num_number=Cast('spot_number', IntegerField())
    ).order_by('num_number')
    data = []
    for s in spots:
        allowed = "car" if s.allowed_type == ParkingSpot.AllowedTypeChoices.CAR else "motor"
        
        data.append({
            'id': s.id,
            'spot_number': s.spot_number,
            'is_free': s.is_free,
            'allowed_type': allowed, 
        })
    return JsonResponse(data, safe=False)

@require_POST
def api_toggle_spot(request, spot_id):
    spot = get_object_or_404(ParkingSpot, id=spot_id)
    spot.is_free = not spot.is_free 
    spot.save()
    return JsonResponse({'status': 'success', 'is_free': spot.is_free})


def add_spot_api(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            allowed_type = 'Car' if data.get('allowed') == 'car' else 'Motorcycle'
            is_free = True if data.get('status') == 'empty' else False
            
            new_spot = ParkingSpot.objects.create(
                spot_number=data.get('number'),
                allowed_type=allowed_type,
                is_free=is_free
            )
            return JsonResponse({'ok': True, 'id': new_spot.id})
        except Exception as e:
            return JsonResponse({'ok': False, 'error': str(e)}, status=400)
    return JsonResponse({'ok': False}, status=405)


@require_http_methods(["DELETE", "POST"]) 
def delete_spot_api(request, spot_id):
    try:
        spot = get_object_or_404(ParkingSpot, id=spot_id)
        spot.delete()
        return JsonResponse({'ok': True})
    except Exception as e:
        return JsonResponse({'ok': False, 'error': str(e)}, status=400)