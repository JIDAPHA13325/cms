from django.urls import path
from . import views



urlpatterns = [
    path('', views.pjinfo_list, name='pjinfo_list'),  # แสดงรายการโครงการ
    path('create/', views.pjinfo_create, name='pjinfo_create'),  # เพิ่มโครงการ
    path('<int:pk>/update/', views.pjinfo_update, name='pjinfo_update'),  # แก้ไขโครงการ
    path('<int:pk>/delete/', views.pjinfo_delete, name='pjinfo_delete'),  # ลบโครงการ
    path('<int:pk>/approve/', views.approve_project, name='approve_project'),  # อนุมัติโครงการ



    

]