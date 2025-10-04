from django.contrib import admin
from import_export.admin import ImportExportModelAdmin
from .models import Dwginfo, SpoolInfo, JointInfo


# ...existing code...
from django.contrib import admin

admin.site.site_header = "CONSTRUCTION MANAGEMENT SYSTEM"
admin.site.site_title = "CONSTRUCTION MANAGEMENT SYSTEM"
admin.site.index_title = "CONSTRUCTION MANAGEMENT SYSTEM"
# ...existing code...

@admin.register(Dwginfo)
class DwginfoAdmin(admin.ModelAdmin):
    list_display = ('pjno', 'dwgno', 'areaUnit', 'lineno', 'lineclass', 'shtno', 'revno', 'insu_type', 'test_media', 'fluid')
    search_fields = ('dwgno', 'lineno', 'lineclass', 'pjno__pjname')
    list_filter = ('lineclass', 'insu_type', 'test_media', 'fluid')


class DwginfoAdmin(ImportExportModelAdmin):
    list_display = ('pjno', 'dwgno', 'areaUnit', 'lineno', 'lineclass', 'shtno', 'revno', 'insu_type', 'test_media', 'fluid')
    search_fields = ('dwgno', 'lineno', 'lineclass', 'pjno__pjname')
    list_filter = ('lineclass', 'insu_type', 'test_media', 'fluid')




@admin.register(SpoolInfo)
class SpoolInfoAdmin(admin.ModelAdmin):
    list_display = ('dwgno', 'spoolno')
    search_fields = ('dwgno__dwgno', 'spoolno')
    list_filter = ('dwgno','spoolno')





@admin.register(JointInfo)
class JointInfoAdmin(admin.ModelAdmin):
    list_display = ('dwgno', 'spoolno', 'jointno', 'jointtype', 'weld_location', 'mats', 'matsgrade', 'size', 'sch', 'wallthk')
    search_fields = ('dwgno__dwgno', 'spoolno__spoolno', 'jointno')
    list_filter = ('jointtype', 'weld_location', 'mats', 'matsgrade')


from django.contrib import admin
from .models import FitupInfo

class FitupInfoAdmin(admin.ModelAdmin):
    list_display = ('id', 'dwgno', 'spoolno', 'jointno', 'fitup_sts', 'fitup_date')
    list_filter = ('fitup_sts', 'dwgno', 'spoolno')
    search_fields = ('dwgno__dwgno', 'spoolno__spoolno', 'jointno__jointno')

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        # กรองข้อมูลตามสิทธิ์ของผู้ใช้
        return qs.filter(dwgno__pjno__in=request.user.pjinfo_set.all())

admin.site.register(FitupInfo, FitupInfoAdmin)



from django.contrib import admin
from .models import WeldInfo

@admin.register(WeldInfo)
class WeldInfoAdmin(admin.ModelAdmin):
    list_display = ('dwgno', 'spoolno', 'jointno',  'weld_sts', 'welding_date')
    list_filter = ('dwgno', 'spoolno', 'jointno', 'weld_sts', 'welding_date')
    search_fields = ('dwgno', 'spoolno', 'jointno',  'weld_sts', 'welding_date')






