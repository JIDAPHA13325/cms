from django.contrib import admin
from .models import Crinfo

# ...existing code...
from django.contrib import admin

admin.site.site_header = "CONSTRUCTION MANAGEMENT SYSTEM"
admin.site.site_title = "CONSTRUCTION MANAGEMENT SYSTEM"
admin.site.index_title = "CONSTRUCTION MANAGEMENT SYSTEM"
# ...existing code...

@admin.register(Crinfo)
class CrinfoAdmin(admin.ModelAdmin):
    list_display = ('sub_con_no', 'sub_con_name', 'location', 'po_no', 'cr_status')  # ฟิลด์ที่แสดงใน Admin Panel
    list_filter = ('cr_status',)  # เพิ่มตัวกรองสถานะ
    search_fields = ('sub_con_no', 'sub_con_name', 'location', 'po_no')  # เพิ่มช่องค้นหา
    actions = ['approve_crinfo']  # เพิ่ม Action
    filter_horizontal = ('allowed_users',)  # แสดงฟิลด์ allowed_users ในรูปแบบ Multiple Select
    


    @admin.action(description='Approve selected CRs')
    def approve_crinfo(self, request, queryset):
        # อนุมัติเฉพาะ CRs ที่มีสถานะ 'pending'
        queryset.filter(cr_status='pending').update(cr_status='approved')


