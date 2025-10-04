"""
URL configuration for cmsgcme project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.shortcuts import render, redirect
from django.conf import settings
from django.conf.urls.static import static
from .views import (dashboard, ndt_dashboard, dashboard_data,
                     dashboard_backlog, welder_performance_dashboard,meet_the_team,
                     welder_summary_dashboard, welder_summary_dashboardByDwgno,dashboard_pending
                     ,welder_summary_ndtn_dashboard)


# สร้าง View สำหรับหน้าแรก (เปลี่ยนเส้นทางไปยังหน้า Dashboard)
def root_redirect(request):
    return redirect('login')  # เปลี่ยนเส้นทางไปยังหน้า Dashboard



urlpatterns = [
    path('admin/', admin.site.urls),
    path('auth/', include('authms.urls')),  # เชื่อมต่อ authms
     path('dashboard/', dashboard, name='dashboard'),
    path('', root_redirect, name='root'),  # เส้นทางสำหรับหน้าแรก เปลี่ยนไปยัง Dashboard
    path('projects/', include('pjms.urls')),  # เชื่อมต่อ URL ของแอป pjms
    path('drawings/', include('ppms.urls')),  # เชื่อมต่อ URL ของแอป ppms
    path('crms/', include('crms.urls')),  # เชื่อมต่อ URL ของแอป crms
    path('spms/', include('spms.urls')),  # เชื่อมต่อ URL ของแอป spms
   
    path('ndt_dashboard/', ndt_dashboard, name='ndt_dashboard'),
    path('api/dashboard-data/', dashboard_data, name='dashboard_data'),
    path('dashboard_backlog/', dashboard_backlog, name='dashboard_backlog'),
    path('welder_performance/', welder_performance_dashboard, name='welder_performance_dashboard'),
   
    path('welder-summary/', welder_summary_dashboard, name='welder_summary_dashboard'),


    path('meet-the-team/', meet_the_team, name='meet_the_team'), 

    path('welder-summary-dwgno/',welder_summary_dashboardByDwgno, name='welder_summary_dashboardByDwgno'),


    path('dashboard-pending/',dashboard_pending, name='dashboard_pending'),


   
    path('welder-summary-ndtn/', welder_summary_ndtn_dashboard, name='welder_summary_ndtn_dashboard'),




]

# Serve media files during development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
   