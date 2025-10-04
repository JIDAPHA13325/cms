from django.urls import path
from . import views


urlpatterns = [
    path('', views.dwginfo_list, name='dwginfo_list'),
    path('export/', views.dwginfo_export, name='dwginfo_export'),
    path('import/', views.dwginfo_import, name='dwginfo_import'),
    path('create/', views.dwginfo_create, name='dwginfo_create'),
    path('<int:pk>/update/', views.dwginfo_update, name='dwginfo_update'),
    path('<int:pk>/delete/', views.dwginfo_delete, name='dwginfo_delete'),



    
    path('spools/', views.spoolinfo_list, name='spoolinfo_list'),  # แสดงรายการ SpoolInfo
    path('spools/create/', views.spoolinfo_create, name='spoolinfo_create'),  # สร้าง SpoolInfo
    path('spools/<int:pk>/update/', views.spoolinfo_update, name='spoolinfo_update'),  # แก้ไข SpoolInfo
    path('spools/<int:pk>/delete/', views.spoolinfo_delete, name='spoolinfo_delete'),  # ลบ SpoolInfo

     path('ajax/get-contractor-by-dwgno/', views.get_contractor_by_dwgno, name='get_contractor_by_dwgno'),





    path('jointinfo/', views.jointinfo_list, name='jointinfo_list'),  # แสดงรายการข้อมูล
    path('jointinfo/create/', views.jointinfo_create, name='jointinfo_create'),  # เพิ่มข้อมูล
    path('jointinfo/<int:pk>/update/', views.jointinfo_update, name='jointinfo_update'),  # แก้ไขข้อมูล
    path('jointinfo/<int:pk>/delete/', views.jointinfo_delete, name='jointinfo_delete'),  # ลบข้อมูล
    path('jointinfo/export-csv/', views.jointinfo_export_csv, name='jointinfo_export_csv'),  # เพิ่ม url สำหรับ export csv ของ jointinfo
    
    path('ajax/get_project_by_dwgno/', views.get_project_by_dwgno, name='get_project_by_dwgno'),
    path('get-spools/', views.get_spools_by_dwgno, name='get_spools_by_dwgno'),
    path('ajax/get-dwgno-from-spoolinfo/', views.get_dwgno_from_spoolinfo, name='get_dwgno_from_spoolinfo'),
    path('ajax/check-jointno-duplicate/', views.check_jointno_duplicate, name='check_jointno_duplicate'),
    path('get_wps_by_dwgno/', views.get_wps_by_dwgno, name='get_wps_by_dwgno'),




    path('fitupinfo/', views.fitupinfo_list, name='fitupinfo_list'),
    path('fitupinfo/create/', views.fitupinfo_create, name='fitupinfo_create'),
    path('fitupinfo/<int:pk>/update/', views.fitupinfo_update, name='fitupinfo_update'),
    path('fitupinfo/<int:pk>/delete/', views.fitupinfo_delete, name='fitupinfo_delete'),
    path('fitupinfo/<int:pk>/approve/', views.approve_fitupinfo, name='fitupinfo_approve'),
    path('fitupinfo/<int:pk>/reject/', views.reject_fitupinfo, name='fitupinfo_reject'),

    path('fitupinfo/export_csv/', views.fitupinfo_export_csv, name='fitupinfo_export_csv'),
    path('fitupinfo/export_pdf/', views.fitupinfo_export_pdf, name='fitupinfo_export_pdf'),
 

    path('weldinfo/', views.weldinfo_list, name='weldinfo_list'),
    path('weldinfo/create/', views.weldinfo_create, name='weldinfo_create'),
    path('weldinfo/<int:pk>/update/', views.weldinfo_update, name='weldinfo_update'),
    path('weldinfo/<int:pk>/delete/', views.weldinfo_delete, name='weldinfo_delete'),

    path('weldinfo/<int:pk>/approve/', views.weldinfo_approve, name='weldinfo_approve'),
    path('weldinfo/<int:pk>/reject/', views.weldinfo_reject, name='weldinfo_reject'),

    path('weldinfo/export_csv/', views.weldinfo_export_csv, name='weldinfo_export_csv'),
    path('weldinfo/export_pdf/', views.weldinfo_export_pdf, name='weldinfo_export_pdf'),
    


    
    path('ndtinfo/', views.ndtinfo_list, name='ndtinfo_list'),
    path('ndtinfo/create/', views.ndtinfo_create, name='ndtinfo_create'),
    path('ndtinfo/<int:pk>/update/', views.ndtinfo_update, name='ndtinfo_update'),
    path('ndtinfo/<int:pk>/delete/', views.ndtinfo_delete, name='ndtinfo_delete'),

    path('ndtinfo/export-pdf/', views.ndtinfo_export_pdf, name='ndtinfo_export_pdf'),
    path('ndtinfo/export_csv/', views.ndtinfo_export_csv, name='ndtinfo_export_csv'),




    path('ndtrepinfo/', views.ndtrepinfo_list, name='ndtrepinfo_list'),
    path('ndtrepinfo/create/', views.ndtrepinfo_create, name='ndtrepinfo_create'),
    path('ndtrepinfo/<int:pk>/update/', views.ndtrepinfo_update, name='ndtrepinfo_update'),
    path('ndtrepinfo/<int:pk>/delete/', views.ndtrepinfo_delete, name='ndtrepinfo_delete'),

    path('ndtrepinfo/export_csv/', views.ndtrepinfo_export_csv, name='ndtrepinfo_export_csv'),




    path('ndtrepinfo/<int:pk>/editfile/', views.ndtrepinfo_file_edit, name='ndtrepinfo_file_edit'),




    

    path('history-sheets/', views.historysheet_list, name='historysheet_list'),
    path('history-sheets/generate/', views.generate_history_sheet, name='generate_history_sheet'),



    path('qrcode/spool-list/', views.qrcode_spool_list, name='qrcode_spool_list'),
    path('qrcode/export-pdf/', views.export_qrcode_pdf, name='export_qrcode_pdf'),
    path('qrcode/export-csv/', views.qrsp_export_csv, name='qrsp_export_csv'),




    


    path('insrqinfo/', views.insrqinfo_list, name='insrqinfo_list'),
    path('insrqinfo/create/', views.insrqinfo_create, name='insrqinfo_create'),
    path('insrqinfo/update/<int:pk>/', views.insrqinfo_update, name='insrqinfo_update'),
    path('insrqinfo/delete/<int:pk>/', views.insrqinfo_delete, name='insrqinfo_delete'),

    path('get-lineclass-by-project/', views.get_lineclass_by_project, name='get_lineclass_by_project'),



    path('qrsp/', views.qrsp_list, name='qrsp_list'),
    path('qrsp/create/', views.qrsp_create, name='qrsp_create'),
    path('qrsp/<int:pk>/update/', views.qrsp_update, name='qrsp_update'),
    path('qrsp/<int:pk>/delete/', views.qrsp_delete, name='qrsp_delete'),

    path('export-qrcode/', views.export_qrcode_pdf, name='export_qrcode_pdf'),



    
    path('dwgfconinfo/', views.dwgfconinfo_list, name='dwgfconinfo_list'),
    path('dwgfconinfo/delete/<int:document_id>/', views.dwgfconinfo_delete, name='dwgfconinfo_delete'),
    path('dwgfconinfo/approve/<int:document_id>/', views.dwgfconinfo_approve, name='dwgfconinfo_approve'),



    path('inspdoc/', views.inspdoc_list, name='inspdoc_list'),
    path('inspdoc/create/', views.inspdoc_create, name='inspdoc_create'),
    path('inspdoc/<int:pk>/edit/', views.inspdoc_update, name='inspdoc_update'),
    path('inspdoc/<int:pk>/delete/', views.inspdoc_delete, name='inspdoc_delete'),
    path('inspdoc/<int:pk>/attach/', views.inspdoc_attach_file, name='inspdoc_attach_file'),
    path('inspdoc/<int:pk>/remove/', views.inspdoc_remove_file, name='inspdoc_remove_file'),



    path('tpdocinfo/', views.tpdocinfo_list, name='tpdocinfo_list'),
    path('tpdocinfo/create/', views.tpdocinfo_create, name='tpdocinfo_create'),
    path('tpdocinfo/<int:pk>/edit/', views.tpdocinfo_update, name='tpdocinfo_update'),
    path('tpdocinfo/<int:pk>/delete/', views.tpdocinfo_delete, name='tpdocinfo_delete'),




     path('lcpriority/', views.lcpriority_list, name='lcpriority_list'),
     path('lcpriority/<int:pk>/update-priority/', views.lcpriority_update_priority, name='lcpriority_update_priority'),
     path('lcpriority/add/', views.lcpriority_add, name='lcpriority_add'),
     path('lcpriority/<int:pk>/delete/', views.lcpriority_delete, name='lcpriority_delete'),






    path('insprequir/', views.insprequiredwg_list, name='insprequir_list'),
    path('insprequir/create/', views.insprequiredwg_create, name='insprequir_create'),
    path('insprequir/<int:pk>/update/', views.insprequiredwg_update, name='insprequir_update'),
    path('insprequir/<int:pk>/delete/', views.insprequiredwg_delete, name='insprequir_delete'),

    


    # TpstsInfo CRUD
    path('tpstsinfo/', views.tpstsinfo_list, name='tpstsinfo_list'),
    path('tpstsinfo/create/', views.tpstsinfo_create, name='tpstsinfo_create'),
    path('tpstsinfo/<int:pk>/update/', views.tpstsinfo_update, name='tpstsinfo_update'),
    path('tpstsinfo/<int:pk>/delete/', views.tpstsinfo_delete, name='tpstsinfo_delete'),

    path('ajax/get_project_by_tpno/', views.get_project_by_tpno, name='get_project_by_tpno'),





   
    path('jcainfo/', views.jcainfo_single_page, name='jcainfo_page'),



]