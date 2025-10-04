from django.urls import path
from . import views
from .views import get_wallthk_by_size_and_sch


urlpatterns = [
    path('weldprocess/', views.weldprocess_list, name='weldprocess_list'),  # แสดงรายการข้อมูล
    path('weldprocess/create/', views.weldprocess_create, name='weldprocess_create'),  # เพิ่มข้อมูล
    path('weldprocess/<int:pk>/update/', views.weldprocess_update, name='weldprocess_update'),  # แก้ไขข้อมูล
    path('weldprocess/<int:pk>/delete/', views.weldprocess_delete, name='weldprocess_delete'),  # ลบข้อมูล


    path('pipematerial/', views.pipematerial_list, name='pipematerial_list'),  # แสดงรายการข้อมูล
    path('pipematerial/create/', views.pipematerial_create, name='pipematerial_create'),  # เพิ่มข้อมูล
    path('pipematerial/<int:pk>/update/', views.pipematerial_update, name='pipematerial_update'),  # แก้ไขข้อมูล
    path('pipematerial/<int:pk>/delete/', views.pipematerial_delete, name='pipematerial_delete'),  # ลบข้อมูล


    path('welderinfo/', views.welderinfo_list, name='welderinfo_list'),  # แสดงรายการข้อมูล
    path('welderinfo/create/', views.welderinfo_create, name='welderinfo_create'),  # เพิ่มข้อมูล
    path('welderinfo/<int:pk>/update/', views.welderinfo_update, name='welderinfo_update'),  # แก้ไขข้อมูล
    path('welderinfo/<int:pk>/delete/', views.welderinfo_delete, name='welderinfo_delete'),  # ลบข้อมูล
    path('welderinfo/<int:pk>/approve/', views.welderinfo_approve, name='welderinfo_approve'),
    path('welderinfo/<int:pk>/reject/', views.welderinfo_reject, name='welderinfo_reject'),




    


    path('jotyinfo/', views.jotyinfo_list, name='jotyinfo_list'),  # แสดงรายการข้อมูล
    path('jotyinfo/create/', views.jotyinfo_create, name='jotyinfo_create'),  # เพิ่มข้อมูล
    path('jotyinfo/<int:pk>/update/', views.jotyinfo_update, name='jotyinfo_update'),  # แก้ไขข้อมูล
    path('jotyinfo/<int:pk>/delete/', views.jotyinfo_delete, name='jotyinfo_delete'),  # ลบข้อมูล



    path('materialsgrd/', views.materialsgrd_list, name='materialsgrd_list'),  # แสดงรายการข้อมูล
    path('materialsgrd/create/', views.materialsgrd_create, name='materialsgrd_create'),  # เพิ่มข้อมูล
    path('materialsgrd/<int:pk>/update/', views.materialsgrd_update, name='materialsgrd_update'),  # แก้ไขข้อมูล
    path('materialsgrd/<int:pk>/delete/', views.materialsgrd_delete, name='materialsgrd_delete'),  # ลบข้อมูล



    path('weldcons/', views.weldcons_list, name='weldcons_list'),  # แสดงรายการข้อมูล
    path('weldcons/create/', views.weldcons_create, name='weldcons_create'),  # เพิ่มข้อมูล
    path('weldcons/<int:pk>/update/', views.weldcons_update, name='weldcons_update'),  # แก้ไขข้อมูล
    path('weldcons/<int:pk>/delete/', views.weldcons_delete, name='weldcons_delete'),  # ลบข้อมูล




    path('size/', views.size_list, name='size_list'),  # แสดงรายการข้อมูล
    path('size/create/', views.size_create, name='size_create'),  # เพิ่มข้อมูล
    path('size/<int:pk>/update/', views.size_update, name='size_update'),  # แก้ไขข้อมูล
    path('size/<int:pk>/delete/', views.size_delete, name='size_delete'),  # ลบข้อมูล

    path('size/export/', views.size_export, name='size_export'),  # Export ข้อมูล
    path('size/import/', views.size_import, name='size_import'),  # Import ข้อมูล

    path('size/get_wallthk/', get_wallthk_by_size_and_sch, name='get_wallthk_by_size_and_sch'),

    

    path('ndtmethod/', views.ndtmethod_list, name='ndtmethod_list'),
    path('ndtmethod/create/', views.ndtmethod_create, name='ndtmethod_create'),
    path('ndtmethod/<int:pk>/update/', views.ndtmethod_update, name='ndtmethod_update'),
    path('ndtmethod/<int:pk>/delete/', views.ndtmethod_delete, name='ndtmethod_delete'),







    path('proscons/', views.proscons_list, name='proscons_list'),
    path('proscons/create/', views.proscons_create, name='proscons_create'),
    path('proscons/<int:pk>/edit/', views.proscons_update, name='proscons_update'),
    path('proscons/<int:pk>/delete/', views.proscons_delete, name='proscons_delete'),




    path('isnpdtype/', views.isnpdtype_list, name='isnpdtype_list'),
    path('isnpdtype/create/', views.isnpdtype_create, name='isnpdtype_create'),
    path('isnpdtype/<int:pk>/edit/', views.isnpdtype_update, name='isnpdtype_update'),
    path('isnpdtype/<int:pk>/delete/', views.isnpdtype_delete, name='isnpdtype_delete'),




    #------------------- tpsts CRUD -------------------
    path('tpsts/', views.tpsts_list, name='tpsts_list'),
    path('tpsts/create/', views.tpsts_create, name='tpsts_create'),
    path('tpsts/<int:pk>/edit/', views.tpsts_update, name='tpsts_update'),
    path('tpsts/<int:pk>/delete/', views.tpsts_delete, name='tpsts_delete'),



    path('jtcategory/', views.jtcategory_list, name='jtcategory_list'),
    path('jtcategory/create/', views.jtcategory_create, name='jtcategory_create'),
    path('jtcategory/edit/<int:pk>/', views.jtcategory_edit, name='jtcategory_edit'),
    path('jtcategory/delete/<int:pk>/', views.jtcategory_delete, name='jtcategory_delete'),

]