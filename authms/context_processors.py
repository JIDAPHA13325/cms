from .models import LoginLog
from django.utils import timezone
from django.contrib.sessions.models import Session
from django.contrib.auth.models import User

def login_count(request):
    now = timezone.now()
    # วันนี้
    today_count = LoginLog.objects.filter(login_time__date=now.date()).count()
    # เดือนนี้
    month_count = LoginLog.objects.filter(
        login_time__year=now.year,
        login_time__month=now.month
    ).count()
    # ปีนี้
    year_count = LoginLog.objects.filter(
        login_time__year=now.year
    ).count()
    # รวมทั้งหมด
    total_count = LoginLog.objects.count()
    # Online users (unique)
    sessions = Session.objects.filter(expire_date__gte=now)
    user_ids = set()
    for session in sessions:
        try:
            data = session.get_decoded()
            uid = data.get('_auth_user_id')
            if uid:
                user_ids.add(int(uid))
        except Exception:
            continue
    online_count = User.objects.filter(id__in=user_ids, is_active=True).count()

    # ถ้าผู้ใช้กำลัง logout เอา id ออกจาก user_ids (ลดจำนวนออนไลน์ทันที)
    if request.user.is_authenticated and request.path == '/logout/':
        online_count = max(0, online_count - 1)

    return {
        'login_count_today': today_count,
        'login_count_month': month_count,
        'login_count_year': year_count,
        'login_count_total': total_count,
        'online_user_count': online_count,
    }