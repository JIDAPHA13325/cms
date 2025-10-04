from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.http import HttpResponse
from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.decorators import permission_required

from .models import LoginLog  # เพิ่มบรรทัดนี้

def login_page(request):
    from django.utils import timezone
    from datetime import timedelta
    now = timezone.now()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    last_month = (month_start - timedelta(days=1)).replace(day=1)
    last_month_end = month_start - timedelta(seconds=1)
    # วันนี้
    login_today = LoginLog.objects.filter(login_time__gte=today_start, login_time__lte=now).count()
    # เดือนที่แล้ว
    login_last_month = LoginLog.objects.filter(login_time__gte=last_month, login_time__lte=last_month_end).count()
    # ปีนี้
    year_start = now.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
    login_this_year = LoginLog.objects.filter(login_time__gte=year_start, login_time__lte=now).count()
    # รวมทั้งหมด
    login_count = LoginLog.objects.count()
    # ออนไลน์ตอนนี้ (active ใน 10 นาที)
    online_threshold = now - timedelta(minutes=10)
    online_users = LoginLog.objects.filter(login_time__gte=online_threshold).values('user').distinct().count()
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            # บันทึก log การ login
            LoginLog.objects.create(user=user)
            return redirect('dashboard')
        else:
            return render(request, 'authms/login.html', {
                'error': 'Invalid username or password',
                'login_count': login_count,
                'login_today': login_today,
                'login_last_month': login_last_month,
                'login_this_year': login_this_year,
                'online_users': online_users
            })
    return render(request, 'authms/login.html', {
        'login_count': login_count,
        'login_today': login_today,
        'login_last_month': login_last_month,
        'login_this_year': login_this_year,
        'online_users': online_users
    })


from django.contrib.auth import logout
from django.contrib.sessions.models import Session

def logout_view(request):
    # ลบ session ของ user นี้ออกจากฐานข้อมูล (ถ้ามี session_key)
    if request.user.is_authenticated:
        session_key = request.session.session_key
        if session_key:
            Session.objects.filter(session_key=session_key).delete()
        logout(request)
    return redirect('login')


def register_page(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        # ตรวจสอบว่ารหัสผ่านตรงกันหรือไม่
        if password != confirm_password:
            messages.error(request, 'Passwords do not match!')
            return render(request, 'authms/register.html')

        # ตรวจสอบว่าชื่อผู้ใช้มีอยู่แล้วหรือไม่
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists!')
            return render(request, 'authms/register.html')

        # สร้างผู้ใช้งานใหม่
        User.objects.create_user(username=username, password=password)
        messages.success(request, 'Registration successful! Please log in.')
        return redirect('login')  # เปลี่ยนเส้นทางไปยังหน้า Login

    return render(request, 'authms/register.html')


