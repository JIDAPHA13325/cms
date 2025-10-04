from django.urls import path
from . import views

urlpatterns = [
    path('', views.crinfo_list, name='crinfo_list'),  # แสดงรายการข้อมูล
    path('create/', views.crinfo_create, name='crinfo_create'),  # เพิ่มข้อมูล
    path('<int:pk>/update/', views.crinfo_update, name='crinfo_update'),  # แก้ไขข้อมูล
    path('<int:pk>/delete/', views.crinfo_delete, name='crinfo_delete'),  # ลบข้อมูล
    path('<int:pk>/approve/', views.crinfo_approve, name='crinfo_approve'),  # อนุมัติข้อมูล
]