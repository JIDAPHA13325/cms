from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, permission_required
from .models import WeldProcess
from .forms import WeldProcessForm

from django.core.paginator import Paginator
from django.utils import timezone

@login_required
@permission_required('spms.view_weldprocess', raise_exception=True)
def weldprocess_list(request):
    # เรียงลำดับ ID จากน้อยไปมาก
    weldprocesses = WeldProcess.objects.all().order_by('id')

    # Pagination: Limit to 5 items per page
    paginator = Paginator(weldprocesses, 5)
    page_number = request.GET.get('page') 
    page_obj = paginator.get_page(page_number)

    # คำนวณลำดับเริ่มต้นของรายการในแต่ละหน้า
    start_index = (page_obj.number - 1) * paginator.per_page

    return render(request, 'spms/weldprocess_list.html', {
        'weldprocesses': page_obj.object_list,  # Pass paginated weldprocesses
        'page_obj': page_obj,
        'start_index': start_index,  # ส่งค่าเริ่มต้นของลำดับไปยังเทมเพลต
    })

# เพิ่มข้อมูล (Create)
@login_required
@permission_required('spms.add_weldprocess', raise_exception=True)
def weldprocess_create(request):
    if request.method == 'POST':
        form = WeldProcessForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('weldprocess_list')
    else:
        form = WeldProcessForm()
    return render(request, 'spms/weldprocess_form.html', {'form': form})

# แก้ไขข้อมูล (Update)
@login_required
@permission_required('spms.change_weldprocess', raise_exception=True)
def weldprocess_update(request, pk):
    weldprocess = get_object_or_404(WeldProcess, pk=pk)
    if request.method == 'POST':
        form = WeldProcessForm(request.POST, instance=weldprocess)
        if form.is_valid():
            form.save()
            return redirect('weldprocess_list')
    else:
        form = WeldProcessForm(instance=weldprocess)
    return render(request, 'spms/weldprocess_form.html', {'form': form})

# ลบข้อมูล (Delete)
@login_required
@permission_required('spms.delete_weldprocess', raise_exception=True)
def weldprocess_delete(request, pk):
    weldprocess = get_object_or_404(WeldProcess, pk=pk)
    if request.method == 'POST':
        weldprocess.delete()
        return redirect('weldprocess_list')
    return render(request, 'spms/weldprocess_confirm_delete.html', {'weldprocess': weldprocess})



from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, permission_required
from .models import pipematerial
from .forms import PipeMaterialForm

# แสดงรายการข้อมูล (Read)
@login_required
@permission_required('spms.view_pipematerial', raise_exception=True)
def pipematerial_list(request):
    pipematerials = pipematerial.objects.all()
    return render(request, 'spms/pipematerial_list.html', {'pipematerials': pipematerials})

# เพิ่มข้อมูล (Create)
@login_required
@permission_required('spms.add_pipematerial', raise_exception=True)
def pipematerial_create(request):
    if request.method == 'POST':
        form = PipeMaterialForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('pipematerial_list')
    else:
        form = PipeMaterialForm()
    return render(request, 'spms/pipematerial_form.html', {'form': form})

# แก้ไขข้อมูล (Update)
@login_required
@permission_required('spms.change_pipematerial', raise_exception=True)
def pipematerial_update(request, pk):
    pipematerial_instance = get_object_or_404(pipematerial, pk=pk)
    if request.method == 'POST':
        form = PipeMaterialForm(request.POST, instance=pipematerial_instance)
        if form.is_valid():
            form.save()
            return redirect('pipematerial_list')
    else:
        form = PipeMaterialForm(instance=pipematerial_instance)
    return render(request, 'spms/pipematerial_form.html', {'form': form})

# ลบข้อมูล (Delete)
@login_required
@permission_required('spms.delete_pipematerial', raise_exception=True)
def pipematerial_delete(request, pk):
    pipematerial_instance = get_object_or_404(pipematerial, pk=pk)
    if request.method == 'POST':
        pipematerial_instance.delete()
        return redirect('pipematerial_list')
    return render(request, 'spms/pipematerial_confirm_delete.html', {'pipematerial': pipematerial_instance})



from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, permission_required
from .models import WelderInfo
from .forms import WelderInfoForm
from django.core.paginator import Paginator
from ppms.models import Pjinfo
from django.contrib import messages
# แสดงรายการข้อมูล (Read)
from django.db.models import Q
from django.urls import reverse
from django.contrib.auth.models import User
from django.db.models import Q
from .models import Crinfo

@login_required
@permission_required('spms.can_view_welderinfo', raise_exception=True)
def welderinfo_list(request):
    from django.db.models import Q

    # Search/filter params
    search_contractor = request.GET.get('search_contractor', '').strip()
    search_welderno = request.GET.get('search_welderno', '').strip()
    search_status = request.GET.get('search_status', '').strip()

    if request.user.is_superuser:
        projects = Pjinfo.objects.filter(status='approved')
    else:
        projects = Pjinfo.objects.filter(allowed_users=request.user, status='approved')

    project_id = request.GET.get('project_id')
    selected_project = None
    welderinfos = WelderInfo.objects.none()

    # Superuser: show all welderinfo for all projects
    if request.user.is_superuser:
        welderinfos = WelderInfo.objects.all()
        # Apply filters
        if search_contractor:
            welderinfos = welderinfos.filter(crid__sub_con_name__icontains=search_contractor)
        if search_welderno:
            welderinfos = welderinfos.filter(welderno__icontains=search_welderno)
        if search_status:
            welderinfos = welderinfos.filter(wd_sts=search_status)
        paginator = Paginator(welderinfos, 8)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)
        return render(request, 'spms/welderinfo_list.html', {
            'projects': projects,
            'selected_project': None,
            'welderinfos': page_obj.object_list,
            'page_obj': page_obj,
        })

    # For normal users: Always select a project: if project_id is given, use it; otherwise, use the first allowed project
    if project_id:
        selected_project = get_object_or_404(Pjinfo, id=project_id, allowed_users=request.user, status='approved')
    elif projects.exists():
        selected_project = projects.first()

    # Fetch welderinfos for the selected project
    if selected_project:
        welderinfos = WelderInfo.objects.filter(crid__pjno=selected_project)
        # Apply filters
        if search_contractor:
            welderinfos = welderinfos.filter(crid__sub_con_name__icontains=search_contractor)
        if search_welderno:
            welderinfos = welderinfos.filter(welderno__icontains=search_welderno)
        if search_status:
            welderinfos = welderinfos.filter(wd_sts=search_status)

    paginator = Paginator(welderinfos, 8)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'spms/welderinfo_list.html', {
        'projects': projects,
        'selected_project': selected_project,
        'welderinfos': page_obj.object_list,
        'page_obj': page_obj,
    })

# เพิ่มข้อมูล (Create)


@login_required
def welderinfo_create(request):
    project_id = request.GET.get('project_id')
    selected_project = None
    if project_id:
        try:
            selected_project = Pjinfo.objects.get(id=project_id)
        except Pjinfo.DoesNotExist:
            selected_project = None

    # กรอง contractor ที่ user มีสิทธิ์
    if request.user.is_superuser:
        contractors = Crinfo.objects.all()
    else:
        contractors = Crinfo.objects.filter(allowed_users=request.user)
        if selected_project:
            contractors = contractors.filter(pjno=selected_project)

    if request.method == 'POST':
        form = WelderInfoForm(request.POST, request.FILES, user=request.user, project=selected_project)
        form.fields['crid'].queryset = contractors
        if form.is_valid():
            welderinfo = form.save(commit=False)
            welderinfo.created_by = request.user
            welderinfo.created_at = timezone.now()
            form.save()
            if selected_project:
                return redirect(f'{reverse("welderinfo_list")}?project_id={selected_project.id}')
            else:
                return redirect(reverse("welderinfo_list"))
    else:
        form = WelderInfoForm(user=request.user, project=selected_project)
        form.fields['crid'].queryset = contractors
    return render(request, 'spms/welderinfo_form.html', {'form': form, 'selected_project': selected_project})

@login_required
def welderinfo_update(request, pk):
    welderinfo = get_object_or_404(WelderInfo, pk=pk)
    # กรอง contractor ที่ user มีสิทธิ์
    if request.user.is_superuser:
        contractors = Crinfo.objects.all()
    else:
        contractors = Crinfo.objects.filter(allowed_users=request.user)
        if hasattr(welderinfo.crid, 'pjno'):
            contractors = contractors.filter(pjno=welderinfo.crid.pjno)

    if request.method == 'POST':
        form = WelderInfoForm(request.POST, request.FILES, instance=welderinfo, user=request.user)
        form.fields['crid'].queryset = contractors
        if form.is_valid():
            welderinfo = form.save(commit=False)
            welderinfo.updated_by = request.user
            welderinfo.updated_at = timezone.now()
            form.save()
            project_id = welderinfo.crid.pjno.id if hasattr(welderinfo.crid, 'pjno') else request.GET.get('project_id')
            return redirect(f'{reverse("welderinfo_list")}?project_id={project_id}')
    else:
        form = WelderInfoForm(instance=welderinfo, user=request.user)
        form.fields['crid'].queryset = contractors
    return render(request, 'spms/welderinfo_form.html', {'form': form})

# ลบข้อมูล (Delete)
@login_required
@permission_required('spms.can_delete_welderinfo', raise_exception=True)
def welderinfo_delete(request, pk):
    welderinfo_instance = get_object_or_404(WelderInfo, pk=pk)
    if request.method == 'POST':
        project_id = welderinfo_instance.crid.pjno.id if hasattr(welderinfo_instance.crid, 'pjno') else request.GET.get('project_id')
        welderinfo_instance.delete()
        return redirect(f'{reverse("welderinfo_list")}?project_id={project_id}')
    return render(request, 'spms/welderinfo_confirm_delete.html', {'welderinfo': welderinfo_instance})



from django.shortcuts import redirect, get_object_or_404
from .models import WelderInfo

@login_required
@permission_required('spms.can_approve_welderinfo', raise_exception=True)
def welderinfo_approve(request, pk):
    welder = get_object_or_404(WelderInfo, pk=pk)
    welder.wd_sts = 'approved'
    welder.save()
    # ดึง project_id จาก welderinfo หรือ request.GET
    project_id = welder.crid.pjno.id if hasattr(welder.crid, 'pjno') else None
    if not project_id:
        project_id = request.GET.get('project_id')
    return redirect(f'{reverse("welderinfo_list")}?project_id={project_id}')

@login_required
@permission_required('spms.can_reject_welderinfo', raise_exception=True)
def welderinfo_reject(request, pk):
    welder = get_object_or_404(WelderInfo, pk=pk)
    welder.wd_sts = 'rejected'
    welder.save()
    project_id = welder.crid.pjno.id if hasattr(welder.crid, 'pjno') else None
    if not project_id:
        project_id = request.GET.get('project_id')
    return redirect(f'{reverse("welderinfo_list")}?project_id={project_id}')



from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, permission_required
from .models import WelderInfo

@login_required
@permission_required('spms.can_approve_welderinfo', raise_exception=True)
def welderinfo_approve(request, pk):
    welderinfo = get_object_or_404(WelderInfo, pk=pk)
    if welderinfo.wd_sts != 'approved':  # ตรวจสอบว่าสถานะยังไม่ใช่ approved
        welderinfo.wd_sts = 'approved'
        welderinfo.approved_by = request.user  # บันทึกผู้อนุมัติ
        welderinfo.approved_at = timezone.now()
        welderinfo.save()
    project_id = welderinfo.crid.pjno.id if hasattr(welderinfo.crid, 'pjno') else request.GET.get('project_id')
    return redirect(f'{reverse("welderinfo_list")}?project_id={project_id}')









from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, permission_required
from .models import JoTyinfo
from .forms import JoTyinfoForm

# แสดงรายการข้อมูล (Read)
@login_required
@permission_required('spms.can_view_jotyinfo', raise_exception=True)
def jotyinfo_list(request):
    jotyinfos = JoTyinfo.objects.all().order_by('id')
    from django.core.paginator import Paginator
    paginator = Paginator(jotyinfos, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    start_index = (page_obj.number - 1) * paginator.per_page
    return render(request, 'spms/jotyinfo_list.html', {
        'jotyinfos': page_obj.object_list,
        'page_obj': page_obj,
        'start_index': start_index,
    })

# เพิ่มข้อมูล (Create)
@login_required
@permission_required('spms.can_add_jotyinfo', raise_exception=True)
def jotyinfo_create(request):
    if request.method == 'POST':
        form = JoTyinfoForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('jotyinfo_list')
    else:
        form = JoTyinfoForm()
    return render(request, 'spms/jotyinfo_form.html', {'form': form})

# แก้ไขข้อมูล (Update)
@login_required
@permission_required('spms.can_edit_jotyinfo', raise_exception=True)
def jotyinfo_update(request, pk):
    jotyinfo_instance = get_object_or_404(JoTyinfo, pk=pk)
    if request.method == 'POST':
        form = JoTyinfoForm(request.POST, instance=jotyinfo_instance)
        if form.is_valid():
            form.save()
            return redirect('jotyinfo_list')
    else:
        form = JoTyinfoForm(instance=jotyinfo_instance)
    return render(request, 'spms/jotyinfo_form.html', {'form': form})

# ลบข้อมูล (Delete)
@login_required
@permission_required('spms.can_delete_jotyinfo', raise_exception=True)
def jotyinfo_delete(request, pk):
    jotyinfo_instance = get_object_or_404(JoTyinfo, pk=pk)
    if request.method == 'POST':
        jotyinfo_instance.delete()
        return redirect('jotyinfo_list')
    return render(request, 'spms/jotyinfo_confirm_delete.html', {'jotyinfo': jotyinfo_instance})






from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, permission_required
from .models import MaterialsGrd
from .forms import MaterialsGrdForm

# แสดงรายการข้อมูล (Read)
@login_required
@permission_required('spms.can_view_materialsgrd', raise_exception=True)
def materialsgrd_list(request):
    materialsgrds = MaterialsGrd.objects.all().order_by('id')
    from django.core.paginator import Paginator
    paginator = Paginator(materialsgrds, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    start_index = (page_obj.number - 1) * paginator.per_page
    return render(request, 'spms/materialsgrd_list.html', {
        'materialsgrds': page_obj.object_list,
        'page_obj': page_obj,
        'start_index': start_index,
    })

# เพิ่มข้อมูล (Create)
@login_required
@permission_required('spms.can_add_materialsgrd', raise_exception=True)
def materialsgrd_create(request):
    if request.method == 'POST':
        form = MaterialsGrdForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('materialsgrd_list')
    else:
        form = MaterialsGrdForm()
    return render(request, 'spms/materialsgrd_form.html', {'form': form})

# แก้ไขข้อมูล (Update)
@login_required
@permission_required('spms.can_edit_materialsgrd', raise_exception=True)
def materialsgrd_update(request, pk):
    materialsgrd_instance = get_object_or_404(MaterialsGrd, pk=pk)
    if request.method == 'POST':
        form = MaterialsGrdForm(request.POST, instance=materialsgrd_instance)
        if form.is_valid():
            form.save()
            return redirect('materialsgrd_list')
    else:
        form = MaterialsGrdForm(instance=materialsgrd_instance)
    return render(request, 'spms/materialsgrd_form.html', {'form': form})

# ลบข้อมูล (Delete)
@login_required
@permission_required('spms.can_delete_materialsgrd', raise_exception=True)
def materialsgrd_delete(request, pk):
    materialsgrd_instance = get_object_or_404(MaterialsGrd, pk=pk)
    if request.method == 'POST':
        materialsgrd_instance.delete()
        return redirect('materialsgrd_list')
    return render(request, 'spms/materialsgrd_confirm_delete.html', {'materialsgrd': materialsgrd_instance})




from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, permission_required
from .models import WeldCons
from .forms import WeldConsForm

# แสดงรายการข้อมูล (Read)
@login_required
@permission_required('spms.can_view_weldcons', raise_exception=True)
def weldcons_list(request):
    weldcons_list = WeldCons.objects.all()
    return render(request, 'spms/weldcons_list.html', {'weldcons_list': weldcons_list})

# เพิ่มข้อมูล (Create)
@login_required
@permission_required('spms.can_add_weldcons', raise_exception=True)
def weldcons_create(request):
    if request.method == 'POST':
        form = WeldConsForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('weldcons_list')
    else:
        form = WeldConsForm()
    return render(request, 'spms/weldcons_form.html', {'form': form})

# แก้ไขข้อมูล (Update)
@login_required
@permission_required('spms.can_edit_weldcons', raise_exception=True)
def weldcons_update(request, pk):
    weldcons_instance = get_object_or_404(WeldCons, pk=pk)
    if request.method == 'POST':
        form = WeldConsForm(request.POST, instance=weldcons_instance)
        if form.is_valid():
            form.save()
            return redirect('weldcons_list')
    else:
        form = WeldConsForm(instance=weldcons_instance)
    return render(request, 'spms/weldcons_form.html', {'form': form})

# ลบข้อมูล (Delete)
@login_required
@permission_required('spms.can_delete_weldcons', raise_exception=True)
def weldcons_delete(request, pk):
    weldcons_instance = get_object_or_404(WeldCons, pk=pk)
    if request.method == 'POST':
        weldcons_instance.delete()
        return redirect('weldcons_list')
    return render(request, 'spms/weldcons_confirm_delete.html', {'weldcons': weldcons_instance})









from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, permission_required
from .models import Size
from .forms import SizeForm

# แสดงรายการข้อมูล (Read)
@login_required
@permission_required('spms.can_view_size', raise_exception=True)
def size_list(request):
    sizes = Size.objects.all()
    paginator = Paginator(sizes, 5)  # กำหนดให้มี 5 รายการต่อหน้า
    page_number = request.GET.get('page')  # รับหมายเลขหน้าจาก query parameter
    page_obj = paginator.get_page(page_number)  # ดึงหน้าที่ต้องการ

    # คำนวณลำดับเริ่มต้นของรายการในแต่ละหน้า
    start_index = (page_obj.number - 1) * paginator.per_page

    return render(request, 'spms/size_list.html', {
        'page_obj': page_obj,
        'sizes': page_obj.object_list,
        'start_index': start_index,
    })

# เพิ่มข้อมูล (Create)
@login_required
@permission_required('spms.can_add_size', raise_exception=True)
def size_create(request):
    if request.method == 'POST':
        form = SizeForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('size_list')
    else:
        form = SizeForm()
    return render(request, 'spms/size_form.html', {'form': form})

# แก้ไขข้อมูล (Update)
@login_required
@permission_required('spms.can_edit_size', raise_exception=True)
def size_update(request, pk):
    size_instance = get_object_or_404(Size, pk=pk)
    if request.method == 'POST':
        form = SizeForm(request.POST, instance=size_instance)
        if form.is_valid():
            form.save()
            return redirect('size_list')
    else:
        form = SizeForm(instance=size_instance)
    return render(request, 'spms/size_form.html', {'form': form})

# ลบข้อมูล (Delete)
@login_required
@permission_required('spms.can_delete_size', raise_exception=True)
def size_delete(request, pk):
    size_instance = get_object_or_404(Size, pk=pk)
    if request.method == 'POST':
        size_instance.delete()
        return redirect('size_list')
    return render(request, 'spms/size_confirm_delete.html', {'size': size_instance})



import csv
from django.http import HttpResponse
from django.shortcuts import render, redirect
from .models import Size

# Export ข้อมูลเป็น CSV
@login_required
def size_export(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="sizes.csv"'

    writer = csv.writer(response)
    writer.writerow(['Size', 'Schedule', 'Wall Thickness', 'Description'])

    for size in Size.objects.all():
        writer.writerow([size.size, size.sch, size.wallthk, size.description])

    return response

# Import ข้อมูลจาก CSV
@login_required
def size_import(request):
    if request.method == 'POST':
        csv_file = request.FILES['csv_file']

        if not csv_file.name.endswith('.csv'):
            return render(request, 'spms/size_import.html', {'error': 'File is not CSV format'})

        decoded_file = csv_file.read().decode('utf-8').splitlines()
        reader = csv.reader(decoded_file)

        next(reader)  # ข้าม Header
        for row in reader:
            Size.objects.create(
                size=row[0],
                sch=row[1],
                wallthk=row[2],
                description=row[3]
            )
        return redirect('size_list')

    return render(request, 'spms/size_import.html')


from django.http import JsonResponse
from .models import Size

def get_wallthk_by_size_and_sch(request):
    size = request.GET.get('size')  # Get 'size' from the AJAX request
    sch = request.GET.get('sch')    # Get 'sch' from the AJAX request

    size_obj = Size.objects.filter(size=size, sch=sch).first()  # ใช้ filter().first() แทน get()
    if size_obj:
        return JsonResponse({'wallthk': size_obj.wallthk}, safe=False)
    else:
        return JsonResponse({'error': 'Size or Schedule not found'}, status=404)
    






from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, permission_required
from .models import Ndtmethod
from .forms import NdtmethodForm

@login_required
@permission_required('spms.can_view_ndtmethod', raise_exception=True)
def ndtmethod_list(request):
   
    ndtmethods = Ndtmethod.objects.all().order_by('id')
    paginator = Paginator(ndtmethods, 5)  # แสดงหน้าละ 5 รายการ
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'spms/ndtmethod_list.html', {'ndtmethods': page_obj})
   

@login_required
@permission_required('spms.can_add_ndtmethod', raise_exception=True)
def ndtmethod_create(request):
    if request.method == 'POST':
        form = NdtmethodForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('ndtmethod_list')
    else:
        form = NdtmethodForm()
    return render(request, 'spms/ndtmethod_form.html', {'form': form})

@login_required
@permission_required('spms.can_edit_ndtmethod', raise_exception=True)
def ndtmethod_update(request, pk):
    ndtmethod = get_object_or_404(Ndtmethod, pk=pk)
    if request.method == 'POST':
        form = NdtmethodForm(request.POST, instance=ndtmethod)
        if form.is_valid():
            form.save()
            return redirect('ndtmethod_list')
    else:
        form = NdtmethodForm(instance=ndtmethod)
    return render(request, 'spms/ndtmethod_form.html', {'form': form})

@login_required
@permission_required('spms.can_delete_ndtmethod', raise_exception=True)
def ndtmethod_delete(request, pk):
    ndtmethod = get_object_or_404(Ndtmethod, pk=pk)
    if request.method == 'POST':
        ndtmethod.delete()
        return redirect('ndtmethod_list')
    return render(request, 'spms/ndtmethod_confirm_delete.html', {'ndtmethod': ndtmethod})





#================================================================================


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, permission_required
from .models import ProsCons
from .forms import ProsConsForm

@login_required
@permission_required('spms.can_view_proscons', raise_exception=True)
def proscons_list(request):
    items = ProsCons.objects.all().order_by('-created_at')
    return render(request, 'proscons_list.html', {'items': items})

@login_required
@permission_required('spms.can_add_proscons', raise_exception=True)
def proscons_create(request):
    if request.method == 'POST':
        form = ProsConsForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('proscons_list')
    else:
        form = ProsConsForm()
    return render(request, 'proscons_form.html', {'form': form})

@login_required
@permission_required('spms.can_edit_proscons', raise_exception=True)
def proscons_update(request, pk):
    item = get_object_or_404(ProsCons, pk=pk)
    if request.method == 'POST':
        item.cei = request.POST.get('cei')
        item.cip = request.POST.get('cip')
        item.pei = request.POST.get('pei')
        item.remarks = request.POST.get('remarks')
        item.save()
        return redirect('proscons_list')
    return render(request, 'proscons_form.html', {'item': item})

@login_required
@permission_required('spms.can_delete_proscons', raise_exception=True)
def proscons_delete(request, pk):
    item = get_object_or_404(ProsCons, pk=pk)
    if request.method == 'POST':
        item.delete()
        return redirect('proscons_list')
    return render(request, 'proscons_confirm_delete.html', {'item': item})


#================================================================================
from django.shortcuts import render, get_object_or_404, redirect
from .models import IsnpDType
from .forms import IsnpDTypeForm
from django.core.paginator import Paginator

@login_required
@permission_required('spms.view_isnpdtype', raise_exception=True)
def isnpdtype_list(request):
    items_qs = IsnpDType.objects.all().order_by('id')
    paginator = Paginator(items_qs, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    start_index = (page_obj.number - 1) * paginator.per_page
    return render(request, 'isnpdtype_list.html', {
        'items': page_obj.object_list,
        'page_obj': page_obj,
        'start_index': start_index,
    })

@login_required
@permission_required('spms.add_isnpdtype', raise_exception=True)
def isnpdtype_create(request):
    if request.method == 'POST':
        form = IsnpDTypeForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('isnpdtype_list')
    else:
        form = IsnpDTypeForm()
    return render(request, 'isnpdtype_form.html', {'form': form})

@login_required
@permission_required('spms.change_isnpdtype', raise_exception=True)
def isnpdtype_update(request, pk):
    item = get_object_or_404(IsnpDType, pk=pk)
    if request.method == 'POST':
        form = IsnpDTypeForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            return redirect('isnpdtype_list')
    else:
        form = IsnpDTypeForm(instance=item)
    return render(request, 'isnpdtype_form.html', {'form': form})
@login_required
@permission_required('spms.delete_isnpdtype', raise_exception=True)
def isnpdtype_delete(request, pk):
    item = get_object_or_404(IsnpDType, pk=pk)
    if request.method == 'POST':
        item.delete()
        return redirect('isnpdtype_list')
    return render(request, 'isnpdtype_delete.html', {'item': item})

#================================================================================

from .models import tpsts
from .forms import TpstsForm


# แสดงรายการข้อมูล (Read)
@login_required
@permission_required('spms.view_tpsts', raise_exception=True)
def tpsts_list(request):
    from django.core.paginator import Paginator
    items_qs = tpsts.objects.all().order_by('id')
    paginator = Paginator(items_qs, 8)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    # คำนวณลำดับเริ่มต้นของรายการในแต่ละหน้า (สำหรับ row number ต่อเนื่อง)
    start_index = (page_obj.number - 1) * paginator.per_page
    return render(request, 'spms/tpsts_list.html', {'items': page_obj, 'page_obj': page_obj, 'start_index': start_index})

# เพิ่มข้อมูล (Create)

@login_required
@permission_required('spms.add_tpsts', raise_exception=True)
def tpsts_create(request):
    if request.method == 'POST':
        form = TpstsForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('tpsts_list')
    else:
        form = TpstsForm()
    return render(request, 'spms/tpsts_form.html', {'form': form})

# แก้ไขข้อมูล (Update)

@login_required
@permission_required('spms.change_tpsts', raise_exception=True)
def tpsts_update(request, pk):
    item = get_object_or_404(tpsts, pk=pk)
    if request.method == 'POST':
        form = TpstsForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            return redirect('tpsts_list')
    else:
        form = TpstsForm(instance=item)
    return render(request, 'spms/tpsts_form.html', {'form': form})

# ลบข้อมูล (Delete)
@login_required
@permission_required('spms.delete_tpsts', raise_exception=True)
def tpsts_delete(request, pk):
    item = get_object_or_404(tpsts, pk=pk)
    if request.method == 'POST':
        item.delete()
        return redirect('tpsts_list')
    return render(request, 'spms/tpsts_confirm_delete.html', {'item': item})
#================================================================================
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib import messages
from django.http import JsonResponse
from django.core.paginator import Paginator
from django.db.models import Q
from .models import jt_category
from .forms import JtCategoryForm

@login_required
@permission_required('spms.can_view_jtcategory', raise_exception=True)
def jtcategory_list(request):
    search_query = request.GET.get('search', '')
    jtcategories = jt_category.objects.all()
    
    if search_query:
        jtcategories = jtcategories.filter(
            Q(jtcategory__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    
    jtcategories = jtcategories.order_by('-created_at')
    
    paginator = Paginator(jtcategories, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
    }
    return render(request, 'spms/jtcategory/list.html', context)

@login_required
@permission_required('spms.can_add_jtcategory', raise_exception=True)
def jtcategory_create(request):
    if request.method == 'POST':
        form = JtCategoryForm(request.POST)
        if form.is_valid():
            jtcategory = form.save(commit=False)
            jtcategory.created_by = request.user
            jtcategory.save()
            messages.success(request, 'Joint category created successfully!')
            return redirect('jtcategory_list')
    else:
        form = JtCategoryForm()
    
    return render(request, 'spms/jtcategory/form.html', {'form': form, 'title': 'Create Joint Category'})

@login_required
@permission_required('spms.can_edit_jtcategory', raise_exception=True)
def jtcategory_edit(request, pk):
    jtcategory = get_object_or_404(jt_category, pk=pk)
    
    if request.method == 'POST':
        form = JtCategoryForm(request.POST, instance=jtcategory)
        if form.is_valid():
            jtcategory = form.save(commit=False)
            jtcategory.updated_by = request.user
            jtcategory.save()
            messages.success(request, 'Joint category updated successfully!')
            return redirect('jtcategory_list')
    else:
        form = JtCategoryForm(instance=jtcategory)
    
    return render(request, 'spms/jtcategory/form.html', {'form': form, 'title': 'Edit Joint Category'})

@login_required
@permission_required('spms.can_delete_jtcategory', raise_exception=True)
def jtcategory_delete(request, pk):
    jtcategory = get_object_or_404(jt_category, pk=pk)
    
    if request.method == 'POST':
        jtcategory.delete()
        messages.success(request, 'Joint category deleted successfully!')
        return redirect('jtcategory_list')
    
    return render(request, 'spms/jtcategory/confirm_delete.html', {'object': jtcategory})
#================================================================================