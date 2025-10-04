from django.contrib import admin
from .models import Pjinfo


# ...existing code...
from django.contrib import admin

admin.site.site_header = "CONSTRUCTION MANAGEMENT SYSTEM"
admin.site.site_title = "CONSTRUCTION MANAGEMENT SYSTEM"
admin.site.index_title = "CONSTRUCTION MANAGEMENT SYSTEM"
# ...existing code...
@admin.register(Pjinfo)
class PjinfoAdmin(admin.ModelAdmin):
    list_display = ('pjname', 'pjno', 'client', 'status')  # ฟิลด์ที่แสดงใน Admin Panel
    list_filter = ('status', 'allowed_users')  # เพิ่มตัวกรองสำหรับ allowed_users
    search_fields = ('pjname', 'pjno', 'client')  # เพิ่มช่องค้นหา
    filter_horizontal = ('allowed_users',)  # แสดงฟิลด์ allowed_users ในรูปแบบ Multiple Select

    def get_readonly_fields(self, request, obj=None):
        # หากผู้ใช้ไม่มีสิทธิ์อนุมัติ ให้ฟิลด์ `status` เป็น readonly
        if not request.user.has_perm('pjms.can_approve_project'):
            return ['status']
        return []

    def has_change_permission(self, request, obj=None):
        # อนุญาตให้แก้ไขได้เฉพาะ Superuser หากสถานะเป็น Approved
        if obj and obj.status == 'approved' and not request.user.is_superuser:
            return False
        return super().has_change_permission(request, obj)

    def has_delete_permission(self, request, obj=None):
        # อนุญาตให้ลบได้เฉพาะ Superuser หากสถานะเป็น Approved
        if obj and obj.status == 'approved' and not request.user.is_superuser:
            return False
        return super().has_delete_permission(request, obj)
    


    
    
    