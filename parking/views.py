# parking_management/parking/views.py

from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib import messages
from django.http import HttpResponse

def redirect_based_on_role(user):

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
    return render(request, 'parking/manager/dashboard.html')

def edit_tariff(request):
    return render(request, 'parking/manager/edit_tariff.html')

def operator_dashboard(request):
    return render(request, 'parking/operator/dashboard.html')