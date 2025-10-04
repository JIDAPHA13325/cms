from django.contrib import admin
from import_export.admin import ImportExportModelAdmin
from .models import (
    WeldProcess,
    pipematerial,
   WelderInfo,
   
    JoTyinfo,
    MaterialsGrd,
    WeldCons,
    Size,
    tpsts,
    
)


# ...existing code...
from django.contrib import admin

admin.site.site_header = "SMART CONSTRUCTION MANAGEMENT SYSTEM"
admin.site.site_title = "SMART CONSTRUCTION MANAGEMENT SYSTEM"
admin.site.index_title = "SMART CONSTRUCTION MANAGEMENT SYSTEM"
# ...existing code...

# WeldProcess Admin
@admin.register(WeldProcess)
class WeldProcessAdmin(admin.ModelAdmin):
    list_display = ('name', 'description')  # ฟิลด์ที่แสดงใน Admin Panel
    search_fields = ('name', 'description')  # เพิ่มช่องค้นหา


# PipeMaterial Admin
@admin.register(pipematerial)
class PipeMaterialAdmin(admin.ModelAdmin):
    list_display = ('material', 'description')
    search_fields = ('material', 'description')


# WelderInfo Admin
@admin.register(WelderInfo)
class WelderInfoAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'crid', 'welderno', 'nameFL', 'qf_mats', 'qf_size', 'citizenid',
        'wd_sts', 'created_by', 'created_at', 'updated_by', 'updated_at',
        'approved_by', 'approved_at', 'rejected_by', 'rejected_at'
    )
    search_fields = (
        'crid__id', 'welderno', 'nameFL', 'qf_mats__material', 'qf_size', 'citizenid',
        'wd_sts', 'created_by__username', 'approved_by__username', 'rejected_by__username'
    )
    list_filter = ('wd_sts', 'crid', 'qf_mats', 'created_by', 'approved_by', 'rejected_by')
    readonly_fields = ('created_at', 'updated_at', 'approved_at', 'rejected_at')






# JointTypeInfo Admin
@admin.register(JoTyinfo)
class JoTyinfoAdmin(admin.ModelAdmin):
    list_display = ('jointtype', 'description')
    search_fields = ('jointtype', 'description')


# MaterialsGrade Admin
@admin.register(MaterialsGrd)
class MaterialsGrdAdmin(admin.ModelAdmin):
    list_display = ('matsgrade', 'description')
    search_fields = ('matsgrade', 'description')


# WeldConsumables Admin
@admin.register(WeldCons)
class WeldConsAdmin(admin.ModelAdmin):
    list_display = ('weldcons', 'description')
    search_fields = ('weldcons', 'description')


# Size Admin
@admin.register(Size)
class SizeAdmin(ImportExportModelAdmin):  # ใช้ ImportExportModelAdmin สำหรับ Export/Import
    list_display = ('size', 'sch', 'wallthk', 'description')
    search_fields = ('size', 'sch', 'description')


@admin.register(tpsts)
class tpstsAdmin(admin.ModelAdmin):
    list_display = ('tpsts', 'weigth', 'description')
    search_fields = ('tpsts', 'description')
