from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.http import HttpResponse, JsonResponse
from .forms import VehicleEntryForm, TariffForm, ShiftForm, CopyShiftDayForm
from .models import Vehicle, ParkingRecord, Tariff, Shift , ParkingSpot, ParkingLot, User
from django.utils import timezone
from django.db import transaction
from django.contrib.auth.decorators import login_required, user_passes_test
from django.views.decorators.http import require_POST
from django.db.models.functions import Cast
from django.db.models import IntegerField
import json
from django.views.decorators.http import require_http_methods
import math
from django.utils import timezone
from django.db import transaction
from django.contrib import messages
from django.db.models import Q, Sum, Count, F , Avg, ExpressionWrapper, fields
from django.db.models.functions import TruncDate, TruncDay, TruncWeek, TruncMonth, TruncHour
from django.core.paginator import Paginator
from functools import wraps
from django.core.mail import send_mail
from django.conf import settings
import jdatetime
from django.db import models
from django.db.models.functions import ExtractHour
from django.db import IntegrityError
from django.core.exceptions import ValidationError
from datetime import datetime, time, timedelta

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
                messages.error(request, 'ادمین های سامانه از طریق پنل ورود ادمین می‌توانند وارد شوند.')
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
            messages.error(request,'نام کاربری یا رمز عبور اشتباه است. توجه داشته باشید که ممکن است هر دو به کوچکی و بزرگی حروف حساس باشند.')
            
    return render(request, "parking/login.html")


def logout_view(request):
    logout(request)
    return redirect('login')

def home(request):
    return HttpResponse("<h1>صفحه اصلی</h1><p>کاربر لاگین نکرده است.</p>")

def manager_required(view_func):
    @login_required(login_url='login')
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if request.user.role != 'Manager':
            messages.error(request, "شما اجازه دسترسی به صفحات مدیر را ندارید.")
            return redirect_based_on_role(request.user)
        
        return view_func(request, *args, **kwargs)
    return wrapper

def operator_required(view_func):
    @login_required(login_url='login')
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if request.user.role != 'Operator':
            messages.error(request, "شما اجازه دسترسی به صفحات اپراتور را ندارید.")
            return redirect_based_on_role(request.user)
        return view_func(request, *args, **kwargs)
    return wrapper

def owner_required(view_func):
    @login_required(login_url='login')
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if request.user.role != 'Owner':
            messages.error(request, "شما اجازه دسترسی به صفحات مالک را ندارید.")
            return redirect_based_on_role(request.user)
        
        return view_func(request, *args, **kwargs)
    return wrapper

@manager_required
def manager_dashboard(request):
    active_tariff = Tariff.objects.filter(is_active=True).first()

    now = timezone.now()

    active_shift = Shift.objects.filter(
        start_time__lte=now,
        end_time__gte=now,
        is_cancelled=False
    ).first()

    context = {
        'active_tariff': active_tariff,
        'active_shift': active_shift,
    }

    return render(request, 'parking/manager/dashboard.html', context)

@manager_required
def edit_tariff(request):
    active_tariff = Tariff.objects.filter(is_active=True).first()

    if request.method == "POST":
        form = TariffForm(request.POST, instance=active_tariff)

        if form.is_valid():

            if not form.has_changed():
                messages.warning(request, "تعرفه تغییری نکرده است.")
                return redirect('edit_tariff')

            with transaction.atomic():
                Tariff.objects.filter(is_active=True).update(is_active=False)

                new_tariff = Tariff.objects.create(
                    first_hour_rate=form.cleaned_data['first_hour_rate'],
                    extra_hour_rate=form.cleaned_data['extra_hour_rate'],
                    daily_rate=form.cleaned_data['daily_rate'],
                    changed_by=request.user,
                    is_active=True
                )

            messages.success(request, "تعرفه با موفقیت بروزرسانی شد.")
            return redirect('edit_tariff')

    else:
        form = TariffForm(instance=active_tariff)

    return render(request, 'parking/manager/edit_tariff.html', {
        'form': form,
        'tariff': active_tariff
    })


@manager_required
def tariff_history(request):
    history = Tariff.objects.all().order_by('-created_at')

    from_date = request.GET.get("from")
    if from_date:
        y, m, d = map(int, from_date.split("/"))
        g_date = jdatetime.date(y, m, d).togregorian()
        history = history.filter(created_at__date__gte=g_date)

    to_date = request.GET.get("to")
    if to_date:
        y, m, d = map(int, to_date.split("/"))
        g_date = jdatetime.date(y, m, d).togregorian()
        history = history.filter(created_at__date__lte=g_date)
    
    paginator = Paginator(history, 5)  # مثلا هر صفحه ۵ رکورد
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    context = {
        "history": page_obj,
        "page_obj": page_obj,
    }

    return render(request, 'parking/manager/tariff_history.html', context)

@manager_required
def manage_shifts(request):
    shift_id = request.POST.get('shift_id') or request.GET.get('shift_id')
    instance = None

    if shift_id:
        try:
            instance = Shift.objects.get(pk=shift_id)
        except Shift.DoesNotExist:
            pass

    if request.method == 'POST':
        form = ShiftForm(request.POST, instance=instance)

        if form.is_valid():
            form.save()
            messages.success(request, 'شیفت با موفقیت ثبت/ویرایش شد.')
            return redirect('shifts')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, error)
    else:
        form = ShiftForm(instance=instance)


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
    cancelled_count = sum(1 for shift in shifts_list if shift.is_cancelled == True)

    copy_form = CopyShiftDayForm()

    context = {
        'form': form,
        'shifts': shifts_list,
        'scheduled_count': scheduled_count,
        'active_count': active_count,
        'finished_count': finished_count,
        'cancelled_count' : cancelled_count,
        'copy_form': copy_form,
    }

    return render(request, 'parking/manager/shifts.html', context)

@manager_required
def cancel_shift(request, shift_id):
    shift = get_object_or_404(Shift, id=shift_id)
    shift.is_cancelled = True
    shift.save()
    messages.warning(request, "شیفت کنسل شد.")
    return redirect('shifts')

@manager_required
def copy_shift_day(request):
    if request.method != "POST":
        return redirect("shifts")

    form = CopyShiftDayForm(request.POST)

    if not form.is_valid():
        for field, errors in form.errors.items():
            for error in errors:
                messages.error(request, error)
        return redirect("shifts")

    source_date = form.cleaned_data["source_date"]
    target_date = form.cleaned_data["target_date"]

    source_start = timezone.make_aware(datetime.combine(source_date, time.min))
    source_end = timezone.make_aware(datetime.combine(source_date, time.max))

    shifts = Shift.objects.filter(
        start_time__gte=source_start,
        start_time__lte=source_end,
        is_cancelled=False
    ).order_by("start_time")

    if not shifts.exists():
        messages.warning(request, "برای تاریخ مبدا هیچ شیفتی پیدا نشد.")
        return redirect("shifts")

    day_diff = (target_date - source_date).days

    created_count = 0
    skipped_count = 0

    for shift in shifts:
        new_start = shift.start_time + timedelta(days=day_diff)
        new_end = shift.end_time + timedelta(days=day_diff)

        new_shift = Shift(
            operator=shift.operator,
            start_time=new_start,
            end_time=new_end,
            is_cancelled=False
        )

        try:
            new_shift.full_clean()
            new_shift.save()
            created_count += 1
        except ValidationError:
            skipped_count += 1

    if created_count:
        messages.success(request, f"{created_count} شیفت کپی شد.")
    if skipped_count:
        messages.warning(request, f"{skipped_count} شیفت به دلیل تداخل کپی نشد.")

    return redirect("shifts")


def is_operator(user):
    return user.is_authenticated and user.role == 'Operator'

@operator_required
def operator_dashboard(request):
    
    parking_lot = ParkingLot.objects.first()
    total_capacity = parking_lot.capacity if parking_lot else 0
    
    occupied_count = ParkingSpot.objects.filter(is_free=False).count()
    
    empty_count = ParkingSpot.objects.filter(is_free=True).count()
    
    context = {
        'total_capacity': total_capacity,
        'occupied_count': occupied_count,
        'empty_count': empty_count,
    }
    
    return render(request, 'parking/operator/dashboard.html', context)


@operator_required
def vehicle_entry(request):
    active_records = ParkingRecord.objects.filter(
        exit_time__isnull=True
    ).select_related('vehicle', 'parking_spot').order_by('-entry_time')

    all_vehicles = Vehicle.objects.all().order_by('-id')

    if request.method == 'POST':
        form = VehicleEntryForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            selected_vehicle_type = data['vehicle_type']
            spot = data['parking_spot']

            if selected_vehicle_type == 'Car' and spot.allowed_type == 'Motorcycle':
                messages.error(request, "خطا: خودرو نمی‌تواند در جایگاه موتورسیکلت پارک کند.")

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
                messages.error(request, f"خطا: خودرو با پلاک {full_plate} در حال حاضر در پارکینگ حضور دارد!")
                return render(request, 'parking/operator/vehicle_entry.html', {
                    'form': form, 
                    'all_records': active_records,
                    'all_vehicles': all_vehicles 
                })

            spot = data['parking_spot']
            if not spot.is_free:
                messages.error(request, f"خطا: جای پارک {spot.spot_number} قبلاً اشغال شده است!")
                return render(request, 'parking/operator/vehicle_entry.html', {
                    'form': form, 
                    'all_records': active_records,
                    'all_vehicles': all_vehicles 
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
        'all_records': active_records, 
        'all_vehicles': all_vehicles
    })


@operator_required
def operator_exit_search(request):
    plate_part = request.GET.get('plate', '').strip() 
    city_code = request.GET.get('city_code', '').strip() 
    
    records = None
    searched = False
    
    if plate_part or city_code:
        searched = True
        records = ParkingRecord.objects.filter(exit_time__isnull=True)

        search_query = plate_part
        if city_code:
            search_query += f"-{city_code}"
            
        records = records.filter(vehicle__plate_number__icontains=search_query)
            
    return render(request, 'parking/operator/exit_search.html', {
        'records': records, 
        'plate': plate_part,
        'city_code': city_code,
        'searched': searched
    })


@operator_required
def operator_exit_checkout(request, record_id):
    record = get_object_or_404(ParkingRecord, id=record_id, exit_time__isnull=True)
    
    exit_time = timezone.now()
    duration = exit_time - record.entry_time
    total_seconds = duration.total_seconds()

    actual_hours = int(total_seconds // 3600)
    actual_minutes = int((total_seconds % 3600) // 60)

    total_charged_hours = math.ceil(total_seconds / 3600)  

    tariff = Tariff.objects.filter(is_active=True).last()
    fee = 0
    if tariff:
            full_days = total_charged_hours // 24
            remaining_hours_for_partial_day = total_charged_hours % 24

            fee_for_full_days = full_days * tariff.daily_rate

            fee_for_partial_day = 0
            if remaining_hours_for_partial_day > 0:
                calculated_hourly_for_partial_day = 0
                if remaining_hours_for_partial_day <= 1:
                    calculated_hourly_for_partial_day = tariff.first_hour_rate
                else:
                    calculated_hourly_for_partial_day = tariff.first_hour_rate + (tariff.extra_hour_rate * (remaining_hours_for_partial_day - 1))
                

                fee_for_partial_day = min(calculated_hourly_for_partial_day, tariff.daily_rate)
            
            fee = fee_for_full_days + fee_for_partial_day
    
  
    if request.method == 'POST':
        try:
            record.exit_time = exit_time
            record.total_duration = total_charged_hours
            record.fee = fee
            record.save()
            
            if record.parking_spot:
                spot = record.parking_spot
                spot.is_free = True
                spot.save()
            
            return JsonResponse({
                'ok': True,
                'message': f"خروج خودرو {record.vehicle.plate_number} با موفقیت ثبت و جای پارک آزاد شد."
            })
        except Exception as e:
            return JsonResponse({'ok': False, 'message': str(e)})

    context = {
        'record': record,
        'exit_time': exit_time,
        'hours': actual_hours,
        'minutes': actual_minutes,
        'fee': int(fee), 
    }
    return render(request, 'parking/operator/exit_checkout.html', context)

@operator_required
def operator_spots(request):
    return render(request, "parking/operator/spots.html")

@operator_required
def operator_traffic_history(request):
    
    history = ParkingRecord.objects.all().select_related("vehicle", "operator").order_by("-entry_time")
    
    plate_number = request.GET.get("plate_number")
    if plate_number:
        history = history.filter(vehicle__plate_number__icontains=plate_number)

    return render(request, "parking/operator/traffic_history.html", {
        "history": history,
    })

@owner_required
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

@owner_required
def vehicle_traffic_report(request):

    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    vehicle_type_filter = request.GET.get('vehicle_type')

    rows_per_page = int(request.GET.get('rows', 10))

    traffics = ParkingRecord.objects.all().order_by('-entry_time')

    if date_from:
        try:
            y, m, d = map(int, date_from.split('/'))
            g_date = jdatetime.date(y, m, d).togregorian()
            traffics = traffics.filter(entry_time__date__gte=g_date)
        except:
            pass

    if date_to:
        try:
            y, m, d = map(int, date_to.split('/'))
            g_date = jdatetime.date(y, m, d).togregorian()
            traffics = traffics.filter(entry_time__date__lte=g_date)
        except:
            pass

    if vehicle_type_filter and vehicle_type_filter != 'all':
        v_type_map = {
            'car': 'Car',
            'motorcycle': 'Motorcycle'
        }

        target_type = v_type_map.get(vehicle_type_filter)

        if target_type:
            traffics = traffics.filter(vehicle__vehicle_type=target_type)

    total_count = traffics.count()

    car_count = traffics.filter(
        vehicle__vehicle_type='Car'
    ).count()

    motorcycle_count = traffics.filter(
        vehicle__vehicle_type='Motorcycle'
    ).count()

    if total_count:
        car_percentage = round(car_count * 100 / total_count)
        motor_percentage = 100 - car_percentage
    else:
        car_percentage = 0
        motor_percentage = 0


    paginator = Paginator(traffics, rows_per_page)
    page_number = request.GET.get('page')
    traffics = paginator.get_page(page_number)

    for record in traffics:
        end_time = record.exit_time or timezone.now()
        duration = end_time - record.entry_time

        total_seconds = max(0, int(duration.total_seconds()))
        total_minutes = total_seconds // 60

        record.days = total_minutes // 1440
        remaining_minutes = total_minutes % 1440

        record.hours = remaining_minutes // 60
        record.minutes = remaining_minutes % 60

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
        'rows_per_page': rows_per_page,
    }

    return render(
        request,
        'parking/owner/vehicle_traffic_report.html',
        context
    )

@owner_required
def time_traffic_report(request):

    date_from = request.GET.get('date_from') or ''
    date_to = request.GET.get('date_to') or ''
    group_by = request.GET.get('group_by', 'day')

    records = ParkingRecord.objects.all()

    if date_from:
        try:
            y, m, d = map(int, date_from.split('/'))
            g_date = jdatetime.date(y, m, d).togregorian()
            records = records.filter(entry_time__date__gte=g_date)
        except:
            pass

    if date_to:
        try:
            y, m, d = map(int, date_to.split('/'))
            g_date = jdatetime.date(y, m, d).togregorian()
            records = records.filter(entry_time__date__lte=g_date)
        except:
            pass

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
            avg_stay=Avg(
                F('exit_time') - F('entry_time'),
                filter=Q(exit_time__isnull=False)
            )
        )
        .order_by('-period')
    )

    for stat in stats:
        if group_by == 'week':
            stat['end_period'] = stat['period'] + timedelta(days=6)

        if stat['avg_stay']:
            total_seconds = int(stat['avg_stay'].total_seconds())
            if total_seconds < 60:
                stat['avg_stay_display'] = "کمتر از یک دقیقه"

            else:
                days = total_seconds // (24 * 3600)
                total_seconds %= (24 * 3600)

                hours = total_seconds // 3600
                total_seconds %= 3600

                minutes = total_seconds // 60

                parts = []

                if days:
                    parts.append(f"{days} روز")

                if hours:
                    parts.append(f"{hours} ساعت")

                if minutes:
                    parts.append(f"{minutes} دقیقه")

                stat['avg_stay_display'] = " و ".join(parts)

        else:
            stat['avg_stay_display'] = "-"

    chart_stats = list(reversed(stats))

    labels = []

    if group_by == 'day':
        for s in chart_stats:
            jd = jdatetime.date.fromgregorian(date=s['period'])
            labels.append(jd.strftime("%Y/%m/%d"))

    elif group_by == 'week':
        for s in chart_stats:
            start_week = s['period']
            end_week = start_week + timedelta(days=6)

            j_start = jdatetime.date.fromgregorian(date=start_week)
            j_end = jdatetime.date.fromgregorian(date=end_week)

            labels.append(
                f"از {j_start.strftime('%Y/%m/%d')} تا {j_end.strftime('%Y/%m/%d')}"
            )

    else:
        months = [
            "فروردین", "اردیبهشت", "خرداد", "تیر",
            "مرداد", "شهریور", "مهر", "آبان",
            "آذر", "دی", "بهمن", "اسفند"
        ]

        for s in chart_stats:
            jd = jdatetime.date.fromgregorian(date=s['period'])
            labels.append(f"{months[jd.month-1]} {jd.year}")

    paginator = Paginator(stats, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'daily_stats': page_obj,
        'labels': json.dumps(labels),
        'car_data': json.dumps([s['car_count'] for s in chart_stats]),
        'motor_data': json.dumps([s['motor_count'] for s in chart_stats]),
        'date_from': date_from,
        'date_to': date_to,

        'group_by': group_by,
    }

    return render(
        request,
        'parking/owner/time_traffic_report.html',
        context
    )

@owner_required
def revenue_report(request):
    period = request.GET.get('period', 'daily')
    start_date_str = request.GET.get('start_date')
    end_date_str = request.GET.get('end_date')

    stats_list = []
    
    filter_start = None
    filter_end = None
    trunc_func = TruncDay 
    
    query_set_for_stats = None 

    if start_date_str and end_date_str:
        try:
            y1, m1, d1 = map(int, start_date_str.split('/'))
            y2, m2, d2 = map(int, end_date_str.split('/'))
            
            filter_start = timezone.make_aware(datetime.combine(jdatetime.date(y1, m1, d1).togregorian(), datetime.min.time()))
            filter_end = timezone.make_aware(datetime.combine(jdatetime.date(y2, m2, d2).togregorian(), datetime.max.time()))
            
            trunc_func = TruncDay 
            
            query_set_for_stats = ParkingRecord.objects.filter(exit_time__isnull=False, exit_time__range=(filter_start, filter_end))
            
        except ValueError:
            
            period = 'daily' 
            filter_start = None
            filter_end = None
            trunc_func = TruncDay
  
    if not (filter_start and filter_end):
        now = timezone.localtime(timezone.now())
        if period == 'daily':
            start_date = now.replace(hour=0, minute=0, second=0, microsecond=0)
            query_set_for_stats = ParkingRecord.objects.filter(exit_time__gte=start_date, exit_time__isnull=False)
            trunc_func = TruncHour
        elif period == 'weekly':
            start_date = (now - timedelta(days=6)).replace(hour=0, minute=0, second=0, microsecond=0)
            query_set_for_stats = ParkingRecord.objects.filter(exit_time__gte=start_date, exit_time__isnull=False)
            trunc_func = TruncDay
        elif period == 'monthly':
            start_date = now - timedelta(days=365)
            query_set_for_stats = ParkingRecord.objects.filter(exit_time__gte=start_date, exit_time__isnull=False)
            trunc_func = TruncMonth
        else: 
            start_date = now.replace(hour=0, minute=0, second=0, microsecond=0)
            query_set_for_stats = ParkingRecord.objects.filter(exit_time__gte=start_date, exit_time__isnull=False)
            trunc_func = TruncHour

    if query_set_for_stats is not None:
        stats = query_set_for_stats.annotate(
            period_group=trunc_func('exit_time')
        ).values('period_group').annotate(
            total_revenue=Sum('fee', default=0),
            car_count=Count('id', filter=Q(vehicle__vehicle_type='Car')),
            motor_count=Count('id', filter=Q(vehicle__vehicle_type='Motorcycle')),
            car_revenue=Sum('fee', filter=Q(vehicle__vehicle_type='Car'), default=0),
            motor_revenue=Sum('fee', filter=Q(vehicle__vehicle_type='Motorcycle'), default=0),
        ).order_by('period_group')
        
        if filter_start and filter_end:
            stats_list = list(stats)
        
        elif period == 'daily':
            now = timezone.localtime(timezone.now())
            start_date_for_padding = now.replace(hour=0, minute=0, second=0, microsecond=0)
            stats_dict = {item['period_group'].hour: item for item in stats}
            full_stats_list = []
            for hour in range(24):
                current_hour_time = start_date_for_padding.replace(hour=hour)
                if hour in stats_dict:
                    stats_dict[hour]['period_group'] = current_hour_time 
                    full_stats_list.append(stats_dict[hour])
                else:
                    full_stats_list.append({
                        'period_group': current_hour_time,
                        'total_revenue': 0, 'car_count': 0, 'motor_count': 0,
                        'car_revenue': 0, 'motor_revenue': 0,
                    })
            stats_list = full_stats_list

        elif period == 'weekly':
            now = timezone.localtime(timezone.now())
            start_date_for_padding = (now - timedelta(days=6)).replace(hour=0, minute=0, second=0, microsecond=0)
            stats_dict = {item['period_group'].date(): item for item in stats}
            full_stats_list = []
            for i in range(7):
                current_day = (start_date_for_padding + timedelta(days=i)).date()
                if current_day in stats_dict:
                    stats_dict[current_day]['period_group'] = timezone.make_aware(datetime.combine(current_day, datetime.min.time())) 
                    full_stats_list.append(stats_dict[current_day])
                else:
                    full_stats_list.append({
                        'period_group': timezone.make_aware(datetime.combine(current_day, datetime.min.time())),
                        'total_revenue': 0, 'car_count': 0, 'motor_count': 0,
                        'car_revenue': 0, 'motor_revenue': 0,
                    })
            stats_list = full_stats_list
            
        elif period == 'monthly':
            today_jalali = jdatetime.datetime.now()
            current_month_dt = timezone.localtime(timezone.now())
            stats_dict = {}
            months = [
    "فروردین", "اردیبهشت", "خرداد", "تیر",
    "مرداد", "شهریور", "مهر", "آبان",
    "آذر", "دی", "بهمن", "اسفند"
]
            for item in stats:
                jd = jdatetime.datetime.fromgregorian(datetime=item['period_group'])
                stats_dict[(jd.year, jd.month)] = item

            full_stats_list = []
            current_month = today_jalali.month
            current_year = today_jalali.year
            for i in range(11, -1, -1):
                m = current_month - i
                y = current_year
                while m <= 0: m += 12; y -= 1
                
                if (y, m) in stats_dict:
                    item = stats_dict[(y, m)]
                    item['period_group'] = jdatetime.datetime(y, m, 1).togregorian()
                    item['label'] = f"{months[m-1]} {y}"
                    full_stats_list.append(item)
                else:
                    full_stats_list.append({
                        'period_group': jdatetime.datetime(y, m, 1).togregorian(),
                        'label': f"{months[m-1]} {y}",
                        'total_revenue': 0,
                        'car_count': 0,
                        'motor_count': 0,
                        'car_revenue': 0,
                        'motor_revenue': 0,
                    })
            stats_list = full_stats_list

    chart_data = [
        {
            'label_raw': item['period_group'], 
            'value': int(item['total_revenue'] or 0),
        }
        for item in stats_list
    ]

    context = {
        'table_data': reversed(stats_list),
        'revenue_data': chart_data,
        'current_period': period,
        'start_date': start_date_str, 
        'end_date': end_date_str,
    }
    return render(request, 'parking/owner/revenue_report.html', context)

@owner_required
def operator_report(request):
    period = request.GET.get('period', 'daily')
    now_local = timezone.localtime(timezone.now())

    if period == 'weekly':
        days_count = 7
        start_range = (now_local - timedelta(days=6)).replace(hour=0, minute=0, second=0, microsecond=0)
        chart_title = "گزارش عملکرد ۷ روز اخیر"
    elif period == 'monthly':
        days_count = 30
        start_range = (now_local - timedelta(days=29)).replace(hour=0, minute=0, second=0, microsecond=0)
        chart_title = "گزارش عملکرد ۳۰ روز اخیر"
    else:
        days_count = 1
        start_range = now_local.replace(hour=0, minute=0, second=0, microsecond=0)
        chart_title = "گزارش عملکرد امروز"

    end_range = start_range + timedelta(days=days_count)

    operators = User.objects.filter(role='Operator')

    table_data = []
    total_hours_all = 0
    total_records_all = 0

    for op in operators:

        cancelled_shifts_count = Shift.objects.filter(
            operator=op,
            is_cancelled=True  
        ).filter(
            Q(start_time__lt=end_range) & (Q(end_time__gt=start_range) | Q(end_time__isnull=True))
        ).count()

        op_shifts = Shift.objects.filter(
            operator=op,
            is_cancelled=False
        ).filter(
            Q(start_time__lt=end_range) & (Q(end_time__gt=start_range) | Q(end_time__isnull=True))
        ).order_by('start_time')


        op_name = op.get_full_name() or op.username

        op_shifts = Shift.objects.filter(
            operator=op,
            is_cancelled=False
        ).filter(
            Q(start_time__lt=end_range) & (Q(end_time__gt=start_range) | Q(end_time__isnull=True))
        ).order_by('start_time')

        total_sec_in_range = 0

        for s in op_shifts:
            s_start = timezone.localtime(s.start_time)
            s_end = timezone.localtime(s.end_time) if s.end_time else now_local

            display_start = max(s_start, start_range)
            display_end = min(s_end, end_range)

            if display_end <= display_start:
                continue

            total_sec_in_range += (display_end - display_start).total_seconds()

        record_count = ParkingRecord.objects.filter(
            operator=op
        ).filter(
            Q(entry_time__range=(start_range, end_range)) |
            Q(exit_time__range=(start_range, end_range))
        ).distinct().count()

        hours = round(total_sec_in_range / 3600, 1)

        total_hours_all += hours
        total_records_all += record_count

        
        table_data.append({
            'name': op_name,
            'shifts': op_shifts.count(),
            'cancelled_shifts': cancelled_shifts_count, 
            'hours': hours,
            'count': record_count,
        })

    context = {
        'table_data': table_data,
        'current_period': period,
        'chart_title': chart_title,
        'total_operators': len(table_data),
        'total_hours_all': round(total_hours_all, 1),
        'total_records_all': total_records_all,
    }
    return render(request, 'parking/owner/operator_report.html', context)

@owner_required
def occupancy_report(request):
    parking_lot = ParkingLot.objects.first()
    total_capacity = parking_lot.capacity if parking_lot else 100
    
    period = request.GET.get('period', 'daily')
    start_date_str = request.GET.get('start_date')
    end_date_str = request.GET.get('end_date')
    
    today = datetime.now().date()
    start_date = None
    end_date = today

    if start_date_str and end_date_str:
        try:
            
            start_date = jdatetime.datetime.strptime(start_date_str, '%Y/%m/%d').togregorian().date()
            end_date = jdatetime.datetime.strptime(end_date_str, '%Y/%m/%d').togregorian().date()
            period = 'custom' 
        except ValueError:
            start_date = today 
    else:
        if period == 'weekly':
            start_date = today - timedelta(days=7)
        elif period == 'monthly':
            start_date = today - timedelta(days=30)
        else:
            start_date = today

    occupancy_data = []
    if start_date == end_date:
        records = ParkingRecord.objects.filter(entry_time__date=start_date)
        hourly_stats = records.annotate(hour=ExtractHour('entry_time')).values('hour').annotate(count=Count('id'))
        stats_dict = {item['hour']: item['count'] for item in hourly_stats}
        for h in range(24):
            count = stats_dict.get(h, 0)
            percent = (count / total_capacity) * 100
            occupancy_data.append({'hour': f"{h:02d}:00", 'percent': round(percent, 1)})
    else:
        daily_stats = ParkingRecord.objects.filter(
            entry_time__date__gte=start_date, 
            entry_time__date__lte=end_date
        ).annotate(day=TruncDay('entry_time')).values('day').annotate(count=Count('id')).order_by('day')
        
        for item in daily_stats:
            jalali_date = jdatetime.date.fromgregorian(date=item['day'])
            label = jalali_date.strftime('%m/%d')
            percent = (item['count'] / total_capacity) * 100
            occupancy_data.append({'hour': label, 'percent': round(percent, 1)})

    history = ParkingRecord.objects.filter(
        entry_time__date__gte=start_date, 
        entry_time__date__lte=end_date
    ).annotate(day=TruncDay('entry_time')).values('day').annotate(
        total_cars=Count('id', filter=Q(vehicle__vehicle_type='Car')),
        total_motors=Count('id', filter=Q(vehicle__vehicle_type='Motorcycle'))
    ).order_by('-day')

    table_data = []
    for entry in history:
        peak_info = ParkingRecord.objects.filter(entry_time__date=entry['day']).annotate(
            hour=ExtractHour('entry_time')
        ).values('hour').annotate(cnt=Count('id')).order_by('-cnt').first()
        
        peak_hour = f"{peak_info['hour']:02d}:00" if peak_info else "---"
        max_count = peak_info['cnt'] if peak_info else 0
        
        table_data.append({
            'date': entry['day'],
            'max_occupancy': round((max_count / total_capacity) * 100, 1),
            'peak_hour': peak_hour,
            'car_count': entry['total_cars'],
            'motor_count': entry['total_motors'],
        })

    context = {
        'occupancy_data': occupancy_data,
        'table_data': table_data,
        'period': period,
    }
    return render(request, 'parking/owner/occupancy_report.html', context)

@owner_required
def entry_exit_report(request):
    period = request.GET.get('period', 'daily')
    start_date_str = request.GET.get('start_date')
    end_date_str = request.GET.get('end_date')

    now_local = timezone.localtime(timezone.now())
    start_range = None
    end_range = None
    chart_title = ""

    if start_date_str and end_date_str:
        try:
            start_gregorian = jdatetime.datetime.strptime(start_date_str, '%Y/%m/%d').togregorian().date()
            end_gregorian = jdatetime.datetime.strptime(end_date_str, '%Y/%m/%d').togregorian().date()

            start_range = timezone.make_aware(datetime.combine(start_gregorian, datetime.min.time()))
            end_range = timezone.make_aware(datetime.combine(end_gregorian, datetime.max.time()))

            period = 'custom'
            chart_title = f"گزارش ورودی و خروجی از {start_date_str} تا {end_date_str}"
        except (ValueError, TypeError):
            period = 'daily'

    if period != 'custom':
        if period == 'weekly':
            start_range = (now_local - timedelta(days=6)).replace(hour=0, minute=0, second=0, microsecond=0)
            chart_title = "گزارش ورودی و خروجی ۷ روز اخیر"
        elif period == 'monthly':
            start_range = (now_local - timedelta(days=29)).replace(hour=0, minute=0, second=0, microsecond=0)
            chart_title = "گزارش ورودی و خروجی ۳۰ روز اخیر"
        else:
            start_range = now_local.replace(hour=0, minute=0, second=0, microsecond=0)
            chart_title = "گزارش ورودی و خروجی امروز"

        end_range = now_local

    table_data = []

    if period == 'daily':
        daily_grouped = ParkingRecord.objects.filter(
            entry_time__gte=start_range,
            entry_time__lte=end_range
        ).values('entry_time__hour').annotate(
            car_in=Count('id', filter=Q(vehicle__vehicle_type='Car')),
            car_out=Count('id', filter=Q(vehicle__vehicle_type='Car', exit_time__isnull=False)),
            motor_in=Count('id', filter=Q(vehicle__vehicle_type='Motorcycle')),
            motor_out=Count('id', filter=Q(vehicle__vehicle_type='Motorcycle', exit_time__isnull=False)),
        ).order_by('entry_time__hour')

        for record in daily_grouped:
            hour_str = f"{record['entry_time__hour']}:00"
            table_data.append({
                'date_label_display': hour_str,
                'date_label_raw': hour_str,
                'car_in': record['car_in'],
                'car_out': record['car_out'],
                'motor_in': record['motor_in'],
                'motor_out': record['motor_out'],
                'total_in': record['car_in'] + record['motor_in'],
                'total_out': record['car_out'] + record['motor_out'],
            })
    else:
        grouped_records = ParkingRecord.objects.filter(
            entry_time__gte=start_range,
            entry_time__lte=end_range
        ).annotate(
            day=TruncDate('entry_time')
        ).values('day').annotate(
            car_in=Count('id', filter=Q(vehicle__vehicle_type='Car')),
            car_out=Count('id', filter=Q(vehicle__vehicle_type='Car', exit_time__isnull=False)),
            motor_in=Count('id', filter=Q(vehicle__vehicle_type='Motorcycle')),
            motor_out=Count('id', filter=Q(vehicle__vehicle_type='Motorcycle', exit_time__isnull=False)),
        ).order_by('day')

        for record in grouped_records:
            j_date = jdatetime.date.fromgregorian(date=record['day'])
            table_data.append({
                'date_label_display': j_date.strftime('%Y/%m/%d'),
                'date_label_raw': record['day'].strftime('%Y/%m/%d'),
                'car_in': record['car_in'],
                'car_out': record['car_out'],
                'motor_in': record['motor_in'],
                'motor_out': record['motor_out'],
                'total_in': record['car_in'] + record['motor_in'],
                'total_out': record['car_out'] + record['motor_out'],
            })

    chart_labels = json.dumps(
    [item['date_label_display'] for item in table_data],
    ensure_ascii=False
    )
    chart_entries = json.dumps([item['total_in'] for item in table_data])
    chart_exits = json.dumps([item['total_out'] for item in table_data])

    car_total_in = sum(item['car_in'] for item in table_data)
    car_total_out = sum(item['car_out'] for item in table_data)
    motor_total_in = sum(item['motor_in'] for item in table_data)
    motor_total_out = sum(item['motor_out'] for item in table_data)

    has_data = len(table_data) > 0

    context = {
        'table_data': table_data,
        'chart_labels': chart_labels,
        'chart_entries': chart_entries,
        'chart_exits': chart_exits,
        'car_total_in': car_total_in,
        'car_total_out': car_total_out,
        'motor_total_in': motor_total_in,
        'motor_total_out': motor_total_out,
        'has_data': has_data,
        'period': period,
        'chart_title': chart_title,
        'start_date_display': start_range.strftime('%Y/%m/%d') if start_range else '',
        'end_date_display': end_range.strftime('%Y/%m/%d') if end_range else '',
    }
    return render(request, 'parking/owner/entry_exit_report.html', context)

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

        admin_user = User.objects.filter(role=User.RoleChoices.ADMIN).exclude(email='').first()
        
        if admin_user:
            try:
                send_mail(
                    subject,
                    message,
                    settings.DEFAULT_FROM_EMAIL,
                   [admin_user.email],
                    fail_silently=False,
                )

                messages.success(request, 'پیام شما با موفقیت برای ادمین‌ ارسال شد.')
                return redirect('contact_admin')

            except Exception:
                messages.error(request, 'ارسال پیام با خطا مواجه شد. دوباره تلاش کنید.')
        else:
            messages.error(request, 'در حال حاضر مدیر فعالی برای پاسخگویی وجود ندارد.')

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
            parking_lot = ParkingLot.objects.first()
            if not parking_lot:
                return JsonResponse({'ok': False, 'error': 'تنظیمات پارکینگ یافت نشد.'}, status=400)
            
            current_count = ParkingSpot.objects.count()
            if current_count >= parking_lot.capacity:
                return JsonResponse({'ok': False, 'error': f'ظرفیت پارکینگ تکمیل است (حداکثر {parking_lot.capacity} جایگاه).'}, status=400)

            data = json.loads(request.body)
            spot_number = data.get('number')

            if ParkingSpot.objects.filter(spot_number=spot_number).exists():
                return JsonResponse({
                    'ok': False, 
                    'error': f'جایگاه شماره {spot_number} قبلاً ثبت شده است و نمی‌تواند تکراری باشد.'
                }, status=400)

            allowed_type = 'Car' if data.get('allowed') == 'car' else 'Motorcycle'
            is_free = True if data.get('status') == 'empty' else False
            
            new_spot = ParkingSpot.objects.create(
                spot_number=spot_number,
                allowed_type=allowed_type,
                is_free=is_free, 
                parking_lot=parking_lot
            )
            return JsonResponse({'ok': True, 'id': new_spot.id})
            
        except IntegrityError:
            return JsonResponse({
                'ok': False, 
                'error': 'خطا: این شماره جایگاه قبلاً در سیستم ثبت شده است.'
            }, status=400)
            
        except Exception as e:
            return JsonResponse({'ok': False, 'error': str(e)}, status=400)
            
    return JsonResponse({'ok': False}, status=405)


@require_http_methods(["DELETE", "POST"]) 
def delete_spot_api(request, spot_id):
    try:
        spot = get_object_or_404(ParkingSpot, id=spot_id)

        if not spot.is_free:
            return JsonResponse({
                'ok': False, 
                'error': 'امکان حذف جایگاه پر وجود ندارد.'
            }, status=400)
        
        spot.delete()
        return JsonResponse({'ok': True})
    except Exception as e:
        return JsonResponse({'ok': False, 'error': str(e)}, status=400)