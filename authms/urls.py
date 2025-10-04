from django.urls import path
from .views import login_page, logout_view, register_page

urlpatterns = [
    path('login/', login_page, name='login'),
    path('logout/', logout_view, name='logout'),  # เส้นทางสำหรับ Logout
    path('register/', register_page, name='register'),  # เส้นทางสำหรับ Register
]