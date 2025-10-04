
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, permission_required
from django.db.models import Q
from .models import Dwginfo, insrqinfo
from .forms import DwginfoForm, InsrqinfoForm
from django.http import HttpResponse, FileResponse
from tablib import Dataset
from pjms.models import Pjinfo  # นำเข้าโมเดล Pjinfo เพื่อใช้ในการสร้าง Dwginfo
from django.core.paginator import Paginator
from django.core.exceptions import PermissionDenied
from django.contrib.auth.models import User
from spms.models import Size
from django.utils import timezone
from crms.models import Crinfo 
import csv 
# แสดงรายการข้อมูล (Read) - ปรับปรุงเพื่อจำกัดการเข้าถึงตาม pjno และ ctr
@login_required
@permission_required('ppms.can_view_dwginfo', raise_exception=True)
def dwginfo_list(request):
    search = request.GET.get('search', '')
    ctr_search = request.GET.get('ctr_search', '')
    pjno_search = request.GET.get('pjno_search', '')
    areaunit_search = request.GET.get('areaunit_search', '')
    
    # เริ่มต้นด้วยการดึงข้อมูล drawings ทั้งหมด
    dwgs = Dwginfo.objects.all()
    
    # จำกัดการเข้าถึงข้อมูลตาม user permissions
    # ถ้าไม่ใช่ superuser ให้จำกัดการเข้าถึงเฉพาะ project และ contractor ที่ได้รับอนุญาต
    if not request.user.is_superuser:
        # กรองตาม projects ที่ user มีสิทธิ์เข้าถึง (ใช้ reverse relation)
        allowed_pjnos = Pjinfo.objects.filter(allowed_users=request.user).values_list('id', flat=True)
        
        # กรองตาม contractors ที่ user มีสิทธิ์เข้าถึง (ใช้ related_name ที่ถูกต้อง)
        allowed_ctrs = request.user.allowed_crinfo.all().values_list('id', flat=True)
        
        # กรองข้อมูล drawings ให้แสดงเฉพาะที่ user มีสิทธิ์เข้าถึง
        dwgs = dwgs.filter(
            Q(pjno__id__in=allowed_pjnos) & Q(ctr__id__in=allowed_ctrs)
        )
    
    # กรองตามการค้นหา
    if search: 
        dwgs = dwgs.filter(dwgno__icontains=search)
    if ctr_search:
        dwgs = dwgs.filter(Q(ctr__sub_con_name__icontains=ctr_search) | Q(ctr__sub_con_no__icontains=ctr_search))
    if pjno_search:
        dwgs = dwgs.filter(pjno__pjno__icontains=pjno_search)
    if areaunit_search:
        dwgs = dwgs.filter(areaUnit__icontains=areaunit_search)
    
    paginator = Paginator(dwgs, 8)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    total_count = dwgs.count()
    
    return render(request, 'ppms/dwginfo_list.html', {
        'page_obj': page_obj,
        'total_count': total_count,
    })

# เพิ่มข้อมูล (Create) - ปรับปรุงเพื่อจำกัดสิทธิ์การสร้าง
@login_required
@permission_required('ppms.can_add_dwginfo', raise_exception=True)
def dwginfo_create(request):
    if request.method == 'POST':
        form = DwginfoForm(request.POST)
        
        # จำกัด queryset ของ form ตามสิทธิ์ user
        if not request.user.is_superuser:
            # กรอง projects ที่ user มีสิทธิ์เข้าถึง
            allowed_projects = Pjinfo.objects.filter(
                status='approved', 
                allowed_users=request.user
            )
            # กรอง contractors ที่ user มีสิทธิ์เข้าถึง
            allowed_contractors = request.user.allowed_crinfo.filter(cr_status='approved')
            
            form.fields['pjno'].queryset = allowed_projects
            form.fields['ctr'].queryset = allowed_contractors
        else:
            # Superuser เห็นทุก project และ contractor ที่ approved
            form.fields['pjno'].queryset = Pjinfo.objects.filter(status='approved')
            form.fields['ctr'].queryset = Crinfo.objects.filter(cr_status='approved')
        
        if form.is_valid():
            dwginfo = form.save(commit=False)
            
            # ตรวจสอบอีกครั้งว่า user มีสิทธิ์สร้างข้อมูลสำหรับ project และ contractor นี้
            if not request.user.is_superuser:
                selected_project = dwginfo.pjno
                selected_contractor = dwginfo.ctr
                
                # ตรวจสอบสิทธิ์ project
                if not selected_project.allowed_users.filter(id=request.user.id).exists():
                    form.add_error('pjno', 'You do not have permission to create drawings for this project.')
                    return render(request, 'ppms/dwginfo_form.html', {'form': form})
                
                # ตรวจสอบสิทธิ์ contractor
                if selected_contractor and not request.user.allowed_crinfo.filter(id=selected_contractor.id).exists():
                    form.add_error('ctr', 'You do not have permission to create drawings for this contractor.')
                    return render(request, 'ppms/dwginfo_form.html', {'form': form})
            
            # ตั้งค่าข้อมูลการสร้าง
            dwginfo.created_by = request.user
            dwginfo.created_at = timezone.now()
            dwginfo.user = request.user
            dwginfo.save()
            return redirect('dwginfo_list')
    else:
        form = DwginfoForm()
        
        # จำกัด queryset ของ form ตามสิทธิ์ user สำหรับ GET request
        if not request.user.is_superuser:
            # กรอง projects ที่ user มีสิทธิ์เข้าถึง
            allowed_projects = Pjinfo.objects.filter(
                status='approved', 
                allowed_users=request.user
            )
            # กรอง contractors ที่ user มีสิทธิ์เข้าถึง
            allowed_contractors = request.user.allowed_crinfo.filter(cr_status='approved')
            
            form.fields['pjno'].queryset = allowed_projects
            form.fields['ctr'].queryset = allowed_contractors
            
            # ถ้าไม่มี project ที่มีสิทธิ์เข้าถึง ให้แสดงข้อความแจ้งเตือน
            if not allowed_projects.exists():
                from django.contrib import messages
                messages.warning(request, 'You do not have permission to access any projects. Please contact administrator.')
        else:
            # Superuser เห็นทุก project และ contractor ที่ approved
            form.fields['pjno'].queryset = Pjinfo.objects.filter(status='approved')
            form.fields['ctr'].queryset = Crinfo.objects.filter(cr_status='approved')
    
    return render(request, 'ppms/dwginfo_form.html', {'form': form})

@login_required
@permission_required('ppms.can_edit_dwginfo', raise_exception=True)
def dwginfo_update(request, pk):
    dwg = get_object_or_404(Dwginfo, pk=pk)
    
    # ตรวจสอบสิทธิ์การเข้าถึง drawing นี้
    if not request.user.is_superuser:
        # ตรวจสอบว่า user มีสิทธิ์เข้าถึง project และ contractor ของ drawing นี้หรือไม่
        user_allowed_pjnos = Pjinfo.objects.filter(allowed_users=request.user)
        user_allowed_ctrs = request.user.allowed_crinfo.all()
        
        if (dwg.pjno not in user_allowed_pjnos or 
            dwg.ctr not in user_allowed_ctrs):
            from django.core.exceptions import PermissionDenied
            raise PermissionDenied("You don't have permission to edit this drawing.")
    
    if request.method == 'POST':
        form = DwginfoForm(request.POST, instance=dwg)
        
        # จำกัด queryset ของ form ตามสิทธิ์ user
        if not request.user.is_superuser:
            # กรอง projects ที่ user มีสิทธิ์เข้าถึง
            allowed_projects = Pjinfo.objects.filter(
                status='approved', 
                allowed_users=request.user
            )
            # กรอง contractors ที่ user มีสิทธิ์เข้าถึง
            allowed_contractors = request.user.allowed_crinfo.filter(cr_status='approved')
            
            form.fields['pjno'].queryset = allowed_projects
            form.fields['ctr'].queryset = allowed_contractors
        else:
            # Superuser เห็นทุก project และ contractor ที่ approved
            form.fields['pjno'].queryset = Pjinfo.objects.filter(status='approved')
            form.fields['ctr'].queryset = Crinfo.objects.filter(cr_status='approved')
        
        if form.is_valid():
            dwginfo = form.save(commit=False)
            
            # ตรวจสอบอีกครั้งว่า user มีสิทธิ์แก้ไขข้อมูลสำหรับ project และ contractor นี้
            if not request.user.is_superuser:
                selected_project = dwginfo.pjno
                selected_contractor = dwginfo.ctr
                
                # ตรวจสอบสิทธิ์ project
                if not selected_project.allowed_users.filter(id=request.user.id).exists():
                    form.add_error('pjno', 'You do not have permission to edit drawings for this project.')
                    return render(request, 'ppms/dwginfo_edit.html', {'form': form})
                
                # ตรวจสอบสิทธิ์ contractor
                if selected_contractor and not request.user.allowed_crinfo.filter(id=selected_contractor.id).exists():
                    form.add_error('ctr', 'You do not have permission to edit drawings for this contractor.')
                    return render(request, 'ppms/dwginfo_edit.html', {'form': form})
            
            # ตั้งค่าข้อมูลการแก้ไข
            dwginfo.updated_by = request.user
            dwginfo.updated_at = timezone.now()
            dwginfo.save()
            return redirect('dwginfo_list')
    else:
        form = DwginfoForm(instance=dwg)
        
        # จำกัด queryset ของ form ตามสิทธิ์ user สำหรับ GET request
        if not request.user.is_superuser:
            # กรอง projects ที่ user มีสิทธิ์เข้าถึง
            allowed_projects = Pjinfo.objects.filter(
                status='approved', 
                allowed_users=request.user
            )
            # กรอง contractors ที่ user มีสิทธิ์เข้าถึง
            allowed_contractors = request.user.allowed_crinfo.filter(cr_status='approved')
            
            form.fields['pjno'].queryset = allowed_projects
            form.fields['ctr'].queryset = allowed_contractors
        else:
            # Superuser เห็นทุก project และ contractor ที่ approved
            form.fields['pjno'].queryset = Pjinfo.objects.filter(status='approved')
            form.fields['ctr'].queryset = Crinfo.objects.filter(cr_status='approved')
    
    return render(request, 'ppms/dwginfo_edit.html', {'form': form})

# ลบข้อมูล (Delete) - เพิ่มการตรวจสอบสิทธิ์
@login_required
@permission_required('ppms.can_delete_dwginfo', raise_exception=True)
def dwginfo_delete(request, pk):
    dwg = get_object_or_404(Dwginfo, pk=pk)
    
    # ตรวจสอบสิทธิ์การเข้าถึง drawing นี้
    if not request.user.is_superuser:
        user_allowed_pjnos = Pjinfo.objects.filter(allowed_users=request.user)
        user_allowed_ctrs = request.user.allowed_crinfo.all()
        
        if (dwg.pjno not in user_allowed_pjnos or 
            dwg.ctr not in user_allowed_ctrs):
            from django.core.exceptions import PermissionDenied
            raise PermissionDenied("You don't have permission to delete this drawing.")
    
    if request.method == 'POST':
        dwg.delete()
        return redirect('dwginfo_list')
    return render(request, 'ppms/dwginfo_confirm_delete.html', {'dwg': dwg})



def dwginfo_export(request):
    dataset = Dataset()
    
    # จำกัดการ export เฉพาะข้อมูลที่ user มีสิทธิ์เข้าถึง
    dwgs = Dwginfo.objects.all()
    if not request.user.is_superuser:
        allowed_pjnos = Pjinfo.objects.filter(allowed_users=request.user).values_list('id', flat=True)
        allowed_ctrs = request.user.allowed_crinfo.all().values_list('id', flat=True)
        
        from django.db.models import Q
        dwgs = dwgs.filter(
            Q(pjno__id__in=allowed_pjnos) & Q(ctr__id__in=allowed_ctrs)
        )
    
    dataset.headers = [
        'pjno', 'ctr', 'dwgno', 'areaUnit', 'pidNo', 'lineno', 'lineclass',
        'shtno', 'revno', 'insu_type', 'test_media', 'test_prs', 'fluid', 'str_catg', 'calc_no','paintcode','linetype'
    ]
    for dwg in dwgs:
        dataset.append([
            dwg.pjno.pjno if dwg.pjno else '',
            str(dwg.ctr) if dwg.ctr else '',  # Export as "sub_con_no - sub_con_name"
            dwg.dwgno,
            dwg.areaUnit,
            dwg.pidNo,
            dwg.lineno,
            dwg.lineclass,
            dwg.shtno,
            dwg.revno,
            dwg.insu_type,
            dwg.test_media,
            dwg.test_prs,
            dwg.fluid,
            getattr(dwg, 'str_catg', ''),
            getattr(dwg, 'calc_no', ''),
            dwg.paintcode,
            dwg.linetype,
        ])
    response = HttpResponse(dataset.csv, content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="dwginfo.csv"'
    return response

# ...existing code...

def resolve_contractor(crinfo_model, value):
    """
    Helper to resolve contractor (Crinfo) from various possible CSV formats.
    - By ID (int)
    - By sub_con_no (string)
    - By sub_con_name (string)
    - By "sub_con_no - sub_con_name" (string)
    """
    if not value:
        return None
    value = str(value).strip()
    # Try by ID
    if value.isdigit():
        try:
            return crinfo_model.objects.get(id=int(value))
        except crinfo_model.DoesNotExist:
            pass
    # Try by "sub_con_no - sub_con_name"
    if '-' in value:
        sub_con_no = value.split('-')[0].strip()
        try:
            return crinfo_model.objects.get(sub_con_no=sub_con_no)
        except crinfo_model.DoesNotExist:
            pass
    # Try by sub_con_no
    try:
        return crinfo_model.objects.get(sub_con_no=value)
    except crinfo_model.DoesNotExist:
        pass
    # Try by sub_con_name
    try:
        return crinfo_model.objects.get(sub_con_name=value)
    except crinfo_model.DoesNotExist:
        pass
    return None

def dwginfo_import(request):
    """
    Import Drawing Info (Dwginfo) from a CSV file.
    Handles encoding issues, column mismatches, and contractor resolution.
    Displays user-friendly error messages in Thai and English.
    """
    error_message = None
    error_rows = []
    if request.method == 'POST' and request.FILES.get('file'):
        dataset = Dataset()
        new_dwgs = request.FILES['file']
        file_content = None
        # Try UTF-8 first, then fallback to latin1 and cp1252
        for encoding in ['utf-8', 'latin1', 'cp1252']:
            try:
                new_dwgs.seek(0)
                file_content = new_dwgs.read().decode(encoding)
                break
            except UnicodeDecodeError:
                continue
        if file_content is None:
            error_message = "File encoding not supported. Please upload a UTF-8 or Latin-1 encoded CSV."
        else:
            # Check for header/data row mismatch before loading
            lines = file_content.splitlines()
            if not lines:
                error_message = "CSV file is empty."
            else:
                header = [h.strip() for h in lines[0].split(',')]
                expected_cols = len(header)
                for i, line in enumerate(lines[1:], start=2):
                    if not line.strip():
                        continue
                    cols = line.split(',')
                    if len(cols) != expected_cols:
                        error_message = (
                            f"CSV row {i} has {len(cols)} columns, but header has {expected_cols}. "
                            "Please check your file for missing or extra columns."
                        )
                        break
            if not error_message:
                try:
                    imported_data = dataset.load(file_content, format='csv')
                except Exception as e:
                    error_message = f"Import failed: {str(e)}"
                else:
                    from crms.models import Crinfo
                    for idx, data in enumerate(imported_data, start=2):
                        try:
                            project = Pjinfo.objects.get(pjno=data[0])  # pjno
                        except Pjinfo.DoesNotExist:
                            error_rows.append(f"Row {idx}: Project '{data[0]}' not found.")
                            continue
                        ctr_instance = resolve_contractor(Crinfo, data[1])
                        if data[1] and not ctr_instance:
                            error_rows.append(
                                f"Row {idx}: Contractor '{data[1]}' not found in the system. Please check the contractor code or name."
                            )
                            continue
                        try:
                            # Support for optional str_catg and calc_no fields (index 13, 14)
                            str_catg = data[13] if len(data) > 13 else None
                            calc_no = data[14] if len(data) > 14 else None
                            if not Dwginfo.objects.filter(
                                pjno=project,
                                ctr=ctr_instance,
                                dwgno=data[2],
                                lineclass=data[6],
                                shtno=data[7],
                                revno=data[8],
                            ).exists():
                                Dwginfo.objects.create(
                                    pjno=project,
                                    ctr=ctr_instance,
                                    dwgno=data[2],
                                    areaUnit=data[3],
                                    pidNo=data[4],
                                    lineno=data[5],
                                    lineclass=data[6],
                                    shtno=data[7],
                                    revno=data[8],
                                    insu_type=data[9],
                                    test_media=data[10],
                                    test_prs=data[11],
                                    fluid=data[12],
                                    
                                    str_catg=str_catg if str_catg not in [None, '', 'None'] else '',
                                    calc_no=calc_no if calc_no not in [None, '', 'None'] else '',
                                    paintcode=data[15] if len(data) > 15 else '',
                                    linetype=data[16] if len(data) > 16 else '',
                                    created_by=request.user,
                                )
                        except Exception as e:
                            error_rows.append(f"แถวที่ {idx}: {str(e)}")
                    if not error_rows:
                        return redirect('dwginfo_list')
                    else:
                        # Combine all row errors for display
                        error_message = (
                            "Import errors found:<br>"
                            + "<br>".join(error_rows)
                            + "<br>Please check your data and try again."
                        )
    return render(request, 'ppms/dwginfo_import.html', {'error_message': error_message})


 #-------------------------------------------------------------------------------------------------------------

from django.contrib.auth.decorators import login_required, permission_required
from django.shortcuts import render, get_object_or_404, redirect
from .models import SpoolInfo, Pjinfo, Dwginfo
from .forms import SpoolInfoForm
from django.core.paginator import Paginator

# แสดงรายการ SpoolInfo
# ...existing code...

@login_required
@permission_required('ppms.can_view_spoolinfo', raise_exception=True)
def spoolinfo_list(request):
    """
    แสดงรายการ SpoolInfo โดยกรองตามสิทธิ์ของผู้ใช้ในทั้ง Project (Pjinfo) และ Contractor (Crinfo)
    - Superuser/Staff: เห็นทุกโปรเจคและทุก Spool
    - User ทั่วไป: เห็นเฉพาะ Spool ที่อยู่ใน Project และ Contractor ที่ allowed_users มี user นี้
    """
    from crms.models import Crinfo  # นำเข้า Crinfo เฉพาะที่ใช้

    if request.user.is_superuser or request.user.is_staff:
        projects = Pjinfo.objects.filter(status='approved')
        spools = SpoolInfo.objects.all().select_related('dwgno', 'dwgno__ctr', 'dwgno__pjno')
    else:
        # Projects ที่ user มีสิทธิ์
        projects = Pjinfo.objects.filter(status='approved', allowed_users=request.user)
        # Contractors ที่ user มีสิทธิ์
        contractors = Crinfo.objects.filter(allowed_users=request.user)
        # SpoolInfo ที่ user มีสิทธิ์ทั้ง Project และ Contractor
        spools = SpoolInfo.objects.filter(
            dwgno__pjno__in=projects,
            dwgno__ctr__in=contractors
        ).select_related('dwgno', 'dwgno__ctr', 'dwgno__pjno')

    # --- ส่วนนี้คือการ filter ตาม search ---
    search = request.GET.get('search', '').strip()
    tpsearch = request.GET.get('tpsearch', '').strip()
    ctr_search = request.GET.get('ctr_search', '').strip()
    if search:
        spools = spools.filter(dwgno__dwgno__icontains=search)
    if tpsearch:
        spools = spools.filter(tpno__icontains=tpsearch)
    if ctr_search:
        spools = spools.filter(dwgno__ctr__sub_con_name__icontains=ctr_search) | spools.filter(dwgno__ctr__sub_con_no__icontains=ctr_search)
    # --------------------------------------

    selected_project = None 

    # Pagination
    paginator = Paginator(spools, 8)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'ppms/spoolinfo_list.html', {
        'projects': projects,
        'spools': page_obj,
        'page_obj': page_obj,
        'selected_project': selected_project,
        'show_contractor': True,  # ส่ง flag ไป template เพื่อแสดง contractor info
    })

# ...existing code...

# สร้าง SpoolInfo
@login_required
@permission_required('ppms.can_add_spoolinfo', raise_exception=True)
def spoolinfo_create(request):
    from crms.models import Crinfo  # Import here to avoid circular import

    # Filter projects by user permission
    if request.user.is_superuser:
        projects = Pjinfo.objects.filter(status='approved')
        contractors = None  # Superuser can see all
    else:
        projects = Pjinfo.objects.filter(status='approved', allowed_users=request.user)
        contractors = Crinfo.objects.filter(allowed_users=request.user)

    # Use project from GET if provided
    project_id = request.GET.get('project_id')
    project = None
    if project_id:
        project = get_object_or_404(Pjinfo, id=project_id, status='approved')
        if request.user.is_superuser:
            dwgno_queryset = Dwginfo.objects.filter(pjno=project)
        else:
            dwgno_queryset = Dwginfo.objects.filter(
                pjno=project,
                ctr__in=contractors
            )
    else:
        # If only one project, select it automatically
        if projects.count() == 1:
            project = projects.first()
            if request.user.is_superuser:
                dwgno_queryset = Dwginfo.objects.filter(pjno=project)
            else:
                dwgno_queryset = Dwginfo.objects.filter(
                    pjno=project,
                    ctr__in=contractors
                )
        else:
            if request.user.is_superuser:
                dwgno_queryset = Dwginfo.objects.filter(pjno__in=projects)
            else:
                dwgno_queryset = Dwginfo.objects.filter(
                    pjno__in=projects,
                    ctr__in=contractors
                )

    if request.method == 'POST':
        form = SpoolInfoForm(request.POST)
        form.fields['dwgno'].queryset = dwgno_queryset
        if form.is_valid():
            spool = form.save(commit=False)
            spool.dwgno = form.cleaned_data['dwgno']
            spool.created_by = request.user
            spool.created_at = timezone.now()
            spool.user = request.user
            spool.save()
            return redirect('spoolinfo_list')
    else:
        form = SpoolInfoForm()
        form.fields['dwgno'].queryset = dwgno_queryset

    return render(request, 'ppms/spoolinfo_form.html', {
        'form': form,
        'projects': projects,
        'project': project,
    })

# แก้ไข SpoolInfo
@login_required
@permission_required('ppms.can_edit_spoolinfo', raise_exception=True)
def spoolinfo_update(request, pk):
    spool = get_object_or_404(SpoolInfo, pk=pk)

    # ตรวจสอบว่า Project ที่สัมพันธ์กับ SpoolInfo ผู้ใช้ได้รับอนุญาตหรือไม่
    if not request.user.is_superuser and not spool.dwgno.pjno.allowed_users.filter(id=request.user.id).exists():
        raise PermissionDenied

    if request.method == 'POST':
        form = SpoolInfoForm(request.POST, instance=spool)
        if form.is_valid():
            spool = form.save(commit=False)
            spool.updated_by = request.user  # ตั้งค่าผู้แก้ไขเป็นผู้ใช้งานที่ล็อกอิน
            spool.updated_at = timezone.now()
            form.save()
            return redirect('spoolinfo_list')
    else:
        form = SpoolInfoForm(instance=spool)
    return render(request, 'ppms/spoolinfo_form.html', {'form': form})


# ลบ SpoolInfo
@login_required
@permission_required('ppms.can_delete_spoolinfo', raise_exception=True)
def spoolinfo_delete(request, pk):
    spool = get_object_or_404(SpoolInfo, pk=pk)

    # ตรวจสอบว่า Project ที่สัมพันธ์กับ SpoolInfo ผู้ใช้ได้รับอนุญาตหรือไม่
    if not request.user.is_superuser and not spool.dwgno.pjno.allowed_users.filter(id=request.user.id).exists():
        raise PermissionDenied

    if request.method == 'POST':
        spool.delete()
        return redirect('spoolinfo_list')
    return render(request, 'ppms/spoolinfo_confirm_delete.html', {'spool': spool})

from django.http import JsonResponse
from .models import Dwginfo

@login_required
def get_contractor_by_dwgno(request):
    dwgno_id = request.GET.get('dwgno_id')
    try:
        dwg = Dwginfo.objects.select_related('ctr').get(id=dwgno_id)
        if dwg.ctr:
            return JsonResponse({
                'sub_con_no': dwg.ctr.sub_con_no,
                'sub_con_name': dwg.ctr.sub_con_name,
                'crname': getattr(dwg.ctr, 'crname', '')  # If you want to use crname
            })
    except Dwginfo.DoesNotExist:
        pass
    return JsonResponse({'sub_con_no': '', 'sub_con_name': '', 'crname': ''})


#_----------------------------------------------------------------------------------------------------



from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, permission_required
from .models import JointInfo, Pjinfo
from .forms import JointInfoForm
from django.db.models import Q

# แสดงรายการข้อมูล (Read)
@login_required
@permission_required('ppms.can_view_jointinfo', raise_exception=True)
def jointinfo_list(request):
    from crms.models import Crinfo  # Import here to avoid circular import
    from django.db.models import Q

    # Filter projects and contractors by user permission
    if request.user.is_superuser or request.user.is_staff:
        projects = Pjinfo.objects.filter(status='approved')
        contractors = Crinfo.objects.all()
        jointinfos = JointInfo.objects.all().select_related('dwgno', 'dwgno__ctr', 'dwgno__pjno', 'spoolno')
    else:
        projects = Pjinfo.objects.filter(status='approved', allowed_users=request.user)
        contractors = Crinfo.objects.filter(allowed_users=request.user)
        jointinfos = JointInfo.objects.filter(
            dwgno__pjno__in=projects,
            dwgno__ctr__in=contractors
        ).select_related('dwgno', 'dwgno__ctr', 'dwgno__pjno', 'spoolno')

    selected_project = None  # No project selection for now

    # Search filters (chained, relational)
    search_dwgno = request.GET.get('search_dwgno', '').strip()
    search_jointno = request.GET.get('search_jointno', '').strip()
    search_jointtype = request.GET.get('search_jointtype', '').strip()
    search_weldloc = request.GET.get('search_weldloc', '').strip()
    search_size = request.GET.get('search_size', '').strip()
    ctr_search = request.GET.get('ctr_search', '').strip()

    # Always chain filters so jointno is filtered within dwgno if both are provided
    if search_dwgno:
        jointinfos = jointinfos.filter(dwgno__dwgno__icontains=search_dwgno)
    if search_jointno:
        # If dwgno is also filtered, this will only show jointno in that dwgno
        jointinfos = jointinfos.filter(jointno__icontains=search_jointno)
    if search_jointtype:
        jointinfos = jointinfos.filter(jointtype__jointtype__icontains=search_jointtype)
    if search_weldloc:
        jointinfos = jointinfos.filter(weld_location__icontains=search_weldloc)
    if search_size:
        jointinfos = jointinfos.filter(size__icontains=search_size)
    if ctr_search:
        jointinfos = jointinfos.filter(
            Q(dwgno__ctr__sub_con_name__icontains=ctr_search) |
            Q(dwgno__ctr__sub_con_no__icontains=ctr_search)
        )

    # Annotate each JointInfo with fitup status (optimize queryset)
    from .models import FitupInfo
    jointinfo_ids = list(jointinfos.values_list('id', flat=True))
    fitup_qs = FitupInfo.objects.filter(jointno_id__in=jointinfo_ids)
    fitup_map = {f.jointno_id: True for f in fitup_qs}
    for jointinfo in jointinfos:
        jointinfo.is_fituped = fitup_map.get(jointinfo.id, False)

    action_status = request.GET.get('search_action_status', '')
    if action_status == 'fit_comp':
        jointinfos = [j for j in jointinfos if getattr(j, 'is_fituped', False)]
    elif action_status == 'fitup':
        jointinfos = [j for j in jointinfos if not getattr(j, 'is_fituped', False)]

    # Pagination
    paginator = Paginator(jointinfos, 8)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'ppms/jointinfo_list.html', {
        'projects': projects,
        'contractors': contractors,
        'jointinfos': page_obj.object_list,
        'page_obj': page_obj,
        'selected_project': selected_project,
        'show_contractor': True,  # For template to display contractor info after project
    })


# เพิ่มข้อมูล (Create)
@login_required
@permission_required('ppms.can_add_jointinfo', raise_exception=True)
def jointinfo_create(request):
    # กรองโปรเจคตามสิทธิ์ user
    if request.user.is_superuser:
        projects = Pjinfo.objects.filter(status='approved')
        contractors = Crinfo.objects.all()
    else:
        projects = Pjinfo.objects.filter(status='approved', allowed_users=request.user)
        contractors = Crinfo.objects.filter(allowed_users=request.user)

    # ถ้ามีแค่ 1 โปรเจค ให้เลือกอัตโนมัติ
    project = projects.first() if projects.count() == 1 else None

    # กรอง dwgno ตามโปรเจคและ contractor ที่ user มีสิทธิ์
    if request.user.is_superuser:
        if project:
            dwgno_queryset = Dwginfo.objects.filter(pjno=project)
        else:
            dwgno_queryset = Dwginfo.objects.filter(pjno__in=projects)
    else:
        if project:
            dwgno_queryset = Dwginfo.objects.filter(pjno=project, ctr__in=contractors)
        else:
            dwgno_queryset = Dwginfo.objects.filter(pjno__in=projects, ctr__in=contractors)

    spoolno_queryset = SpoolInfo.objects.filter(dwgno__in=dwgno_queryset)
    sizes = Size.objects.all()

    if request.method == 'POST':
        form = JointInfoForm(request.POST)
        form.fields['dwgno'].queryset = dwgno_queryset
        form.fields['spoolno'].queryset = spoolno_queryset

        if form.is_valid():
            jointinfo = form.save(commit=False)
            dwgno = form.cleaned_data['dwgno']
            spoolno = form.cleaned_data['spoolno']
            jointno = form.cleaned_data['jointno']
            jointinfo.user = request.user
            jointinfo.created_at = timezone.now()
            jointinfo.created_by = request.user

            if JointInfo.objects.filter(dwgno=dwgno, spoolno=spoolno, jointno=jointno).exists():
                form.add_error('jointno', 'This Joint Number already exists for the selected Drawing and Spool.')
            else:
                jointinfo.save()
                return redirect('jointinfo_list')
    
    else:
        form = JointInfoForm(initial={'wps_no': ''})
        form.fields['dwgno'].queryset = dwgno_queryset
        form.fields['spoolno'].queryset = spoolno_queryset

    return render(request, 'ppms/jointinfo_form.html', {
        'form': form,
        'sizes': sizes,
        'projects': projects,
        'project': project,
    })

    
# แก้ไขข้อมูล (Update)
@login_required
@permission_required('ppms.can_edit_jointinfo', raise_exception=True)
def jointinfo_update(request, pk):
    jointinfo_instance = get_object_or_404(JointInfo, pk=pk)
    project = jointinfo_instance.dwgno.pjno
    selected_project = project
    sizes = Size.objects.all()
    dwgno_queryset = Dwginfo.objects.filter(pjno=project)
    spoolno_queryset = SpoolInfo.objects.filter(dwgno__pjno=project)
    if request.method == 'POST':
        form = JointInfoForm(request.POST, instance=jointinfo_instance)
        form.fields['dwgno'].queryset = dwgno_queryset
        form.fields['spoolno'].queryset = spoolno_queryset
        if form.is_valid():
            jointinfo = form.save(commit=False)
            jointinfo.updated_at = timezone.now()  # ตั้งค่าวันที่แก้ไขเป็นปัจจุบัน
            jointinfo.updated_by = request.user    # ตั้งค่าผู้แก้ไขเป็นผู้ใช้งานที่ล็อกอิน
            jointinfo.save()
            return redirect('jointinfo_list')
    else:
        form = JointInfoForm(instance=jointinfo_instance)
        form.fields['dwgno'].queryset = dwgno_queryset
        form.fields['spoolno'].queryset = spoolno_queryset
    return render(request, 'ppms/joint_edit.html', {
    'form': form,
    'project': project,
    'sizes': sizes,
    'selected_project': selected_project,
    'dwgno_obj': jointinfo_instance.dwgno,
    'spoolno_obj': jointinfo_instance.spoolno,
})

# ลบข้อมูล (Delete)
@login_required
@permission_required('ppms.can_delete_jointinfo', raise_exception=True)
def jointinfo_delete(request, pk):
    jointinfo_instance = get_object_or_404(JointInfo, pk=pk)
    if request.method == 'POST':
        jointinfo_instance.delete()
        return redirect('jointinfo_list')
    return render(request, 'ppms/jointinfo_confirm_delete.html', {'jointinfo': jointinfo_instance})

from django.http import JsonResponse
from .models import Dwginfo

@login_required
def get_project_by_dwgno(request):
    dwgno_id = request.GET.get('dwgno_id')
    try:
        dwg = Dwginfo.objects.get(id=dwgno_id)
        project = dwg.pjno
        return JsonResponse({'pjno': project.pjno, 'pjname': project.pjname})
    except Dwginfo.DoesNotExist:
        return JsonResponse({'pjno': '', 'pjname': ''})

from django.http import JsonResponse
from .models import SpoolInfo

@login_required
def get_spools_by_dwgno(request):
    dwgno_id = request.GET.get('dwgno')
    if dwgno_id:
        spools = SpoolInfo.objects.filter(dwgno_id=dwgno_id).values('id', 'spoolno')
        return JsonResponse(list(spools), safe=False)
    return JsonResponse({'error': 'Invalid dwgno'}, status=400)



from django.http import JsonResponse
from .models import SpoolInfo

@login_required
def get_dwgno_from_spoolinfo(request):
    project_id = request.GET.get('project_id')  # รับ project_id จากคำขอ
    if project_id:
        # กรอง dwgno ที่สัมพันธ์กับโปรเจกต์ที่เลือก
        spools = SpoolInfo.objects.filter(dwgno__pjno_id=project_id).values('dwgno_id', 'dwgno__dwgno').distinct()
        data = [{'id': spool['dwgno_id'], 'dwgno': spool['dwgno__dwgno']} for spool in spools]
    else:
        data = []  # หากไม่มี project_id ให้ส่งข้อมูลว่างกลับไป
    return JsonResponse(data, safe=False)

from django.http import JsonResponse
from .models import JointInfo

@login_required
def check_jointno_duplicate(request):
    if request.method == 'POST':
        dwgno = request.POST.get('dwgno')
        spoolno = request.POST.get('spoolno')
        jointno = request.POST.get('jointno')

        # ตรวจสอบว่ามี jointno ซ้ำหรือไม่
        if JointInfo.objects.filter(dwgno_id=dwgno, spoolno_id=spoolno, jointno=jointno).exists():
            return JsonResponse({'status': 'error', 'message': 'This Joint Number already exists for the selected Drawing and Spool.'})
        return JsonResponse({'status': 'success', 'message': 'Joint Number is valid.'})

    return JsonResponse({'status': 'error', 'message': 'Invalid request method.'}, status=400)
 

@login_required
@permission_required('ppms.can_view_jointinfo', raise_exception=True) 
def jointinfo_export_csv(request):
    # กรองโปรเจคตามสิทธิ์ผู้ใช้
    if request.user.is_superuser:
        projects = Pjinfo.objects.filter(status='approved')
        jointinfos = JointInfo.objects.all()
    else:
        projects = Pjinfo.objects.filter(status='approved', allowed_users=request.user)
        jointinfos = JointInfo.objects.filter(dwgno__pjno__in=projects)

    # Check for selected_ids (from checkboxes) FIRST
    selected_ids = request.GET.getlist('selected_ids')
    selected_ids = [i for i in selected_ids if i]
    selected_ids_int = []
    try:
        selected_ids_int = [int(i) for i in selected_ids if str(i).isdigit()]
    except Exception:
        selected_ids_int = []

    if selected_ids_int:
        # Export only checked rows, ignore all other filters
        jointinfos = JointInfo.objects.filter(id__in=selected_ids_int)
    else:
        # No checkbox selected, export all filtered
        project_id = request.GET.get('project_id')
        if project_id:
            jointinfos = jointinfos.filter(dwgno__pjno__id=project_id)

        # Apply all search filters (same as jointinfo_list)
        search_dwgno = request.GET.get('search_dwgno', '').strip()
        search_jointno = request.GET.get('search_jointno', '').strip()
        search_jointtype = request.GET.get('search_jointtype', '').strip()
        search_weldloc = request.GET.get('search_weldloc', '').strip()
        search_size = request.GET.get('search_size', '').strip()
        if search_dwgno:
            jointinfos = jointinfos.filter(dwgno__dwgno__icontains=search_dwgno)
        if search_jointno:
            jointinfos = jointinfos.filter(jointno__icontains=search_jointno)
        if search_jointtype:
            jointinfos = jointinfos.filter(jointtype__jointtype__icontains=search_jointtype)
        if search_weldloc:
            jointinfos = jointinfos.filter(weld_location__icontains=search_weldloc)
        if search_size:
            jointinfos = jointinfos.filter(size__icontains=search_size)

    # Prepare CSV response
    import csv
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="jointinfo.csv"'
    writer = csv.writer(response)
    writer.writerow([
        'Drawing No', 'Spool No', 'Joint No', 'Joint Type', 'Weld Location',
        'Material', 'Grade', 'Size', 'Schedule', 'Wall Thickness'
    ])
    for j in jointinfos:
        writer.writerow([
            getattr(j.dwgno, 'dwgno', ''),
            getattr(j.spoolno, 'spoolno', ''),
            j.jointno,
            getattr(j.jointtype, 'jointtype', ''),
            j.weld_location,
            getattr(j.mats, 'material', ''),
            getattr(j.matsgrade, 'matsgrade', ''),
            getattr(j, 'size_display', ''),
            getattr(j, 'sch', ''),
            getattr(j, 'wallthk', ''),
        ])
    return response
from .models import Dwginfo, insrqinfo
@login_required
def get_wps_by_dwgno(request):
    dwgno_id = request.GET.get('dwgno_id')
    wps_no = ''
    if dwgno_id:
        try:
            dwg = Dwginfo.objects.get(id=dwgno_id)
            lineclass_str = getattr(dwg, 'lineclass', None)
            if lineclass_str:
                # filter ด้วย lineclass__lineclass (string)
                info = insrqinfo.objects.filter(lineclass__lineclass=lineclass_str).first()
                if info:
                    wps_no = info.wps_no
        except Dwginfo.DoesNotExist:
            pass
    return JsonResponse({'wps_no': wps_no})

#-------------------------------------------------------------------------------------------------------

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, permission_required
from django.core.paginator import Paginator
from .models import FitupInfo, Pjinfo
from .forms import FitupInfoForm
from django.db.models import Q
from django.http import JsonResponse

from django.db.models import Exists, OuterRef
from .models import WeldInfo

@login_required 
@permission_required('ppms.can_view_fitupinfo', raise_exception=True)
def fitupinfo_list(request):
    from crms.models import Crinfo  # Import here to avoid circular import

    # Filter projects and contractors by user permission
    if request.user.is_superuser or request.user.is_staff:
        projects = Pjinfo.objects.filter(status='approved')
        contractors = Crinfo.objects.all()
        fitupinfos = FitupInfo.objects.all().select_related('dwgno', 'dwgno__ctr', 'dwgno__pjno', 'spoolno', 'jointno')
    else:
        projects = Pjinfo.objects.filter(status='approved', allowed_users=request.user)
        contractors = Crinfo.objects.filter(allowed_users=request.user)
        fitupinfos = FitupInfo.objects.filter(
            dwgno__pjno__in=projects,
            dwgno__ctr__in=contractors
        ).select_related('dwgno', 'dwgno__ctr', 'dwgno__pjno', 'spoolno', 'jointno')

    project_id = request.GET.get('project_id')
    contractor_id = request.GET.get('contractor_id')
    search_dwgno = request.GET.get('search_dwgno', '').strip()
    search_jointno = request.GET.get('search_jointno', '').strip()
    search_fitup_sts = request.GET.get('search_fitup_sts', '')
    search_fitup_date_from = request.GET.get('search_fitup_date_from', '').strip()
    search_fitup_date_to = request.GET.get('search_fitup_date_to', '').strip()
    search_action_status = request.GET.get('search_action_status', '').strip()

    selected_project = None
    selected_contractor = None

    if project_id:
        if request.user.is_superuser or request.user.is_staff:
            selected_project = get_object_or_404(Pjinfo, id=project_id, status='approved')
        else:
            selected_project = get_object_or_404(Pjinfo, id=project_id, status='approved', allowed_users=request.user)
        fitupinfos = fitupinfos.filter(dwgno__pjno=selected_project)

    if contractor_id:
        if request.user.is_superuser or request.user.is_staff:
            selected_contractor = get_object_or_404(Crinfo, id=contractor_id)
        else:
            selected_contractor = get_object_or_404(Crinfo, id=contractor_id, allowed_users=request.user)
        fitupinfos = fitupinfos.filter(dwgno__ctr=selected_contractor)

    if search_dwgno:
        fitupinfos = fitupinfos.filter(dwgno__dwgno__icontains=search_dwgno)
    if search_jointno:
        fitupinfos = fitupinfos.filter(jointno__jointno__icontains=search_jointno)
    if search_fitup_sts:
        fitupinfos = fitupinfos.filter(fitup_sts=search_fitup_sts)
    
    # Filter by fitup date range
    if search_fitup_date_from:
        try:
            from_date = timezone.datetime.strptime(search_fitup_date_from, '%Y-%m-%d').date()
            fitupinfos = fitupinfos.filter(fitup_date__gte=from_date)
        except ValueError:
            pass  # Ignore invalid date format
            
    if search_fitup_date_to:
        try:
            to_date = timezone.datetime.strptime(search_fitup_date_to, '%Y-%m-%d').date()
            fitupinfos = fitupinfos.filter(fitup_date__lte=to_date)
        except ValueError:
            pass  # Ignore invalid date format

    # Annotate has_weldinfo for action filter
    fitupinfos = fitupinfos.annotate(
        has_weldinfo=Exists(
            WeldInfo.objects.filter(
                dwgno=OuterRef('dwgno'),
                spoolno=OuterRef('spoolno'),
                jointno=OuterRef('jointno')
            )
        )
    )

    if search_action_status == 'wc':
        fitupinfos = fitupinfos.filter(fitup_sts='approved', has_weldinfo=True)
    elif search_action_status == 'rdw':
        fitupinfos = fitupinfos.filter(fitup_sts='approved', has_weldinfo=False)

    paginator = Paginator(fitupinfos, 8)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'ppms/fitupinfo_list.html', {
        'projects': projects,
        'contractors': contractors,
        'fitupinfos': page_obj.object_list,
        'page_obj': page_obj,
        'selected_project': selected_project,
        'selected_contractor': selected_contractor,
        'search_dwgno': search_dwgno,
        'search_jointno': search_jointno,
        'search_fitup_sts': search_fitup_sts,
        'search_fitup_date_from': search_fitup_date_from,
        'search_fitup_date_to': search_fitup_date_to,
        'search_action_status': search_action_status,
        'show_contractor': True,  # For template to display contractor info after project
    })

# เพิ่มข้อมูล (Create)
@login_required
@permission_required('ppms.can_add_fitupinfo', raise_exception=True)
def fitupinfo_create(request):
    # กรอง Drawing No ตามสิทธิ์ผู้ใช้
    if request.user.is_superuser:
        dwgno_queryset = Dwginfo.objects.filter(pjno__status='approved')
    else:
        dwgno_queryset = Dwginfo.objects.filter(pjno__status='approved', pjno__allowed_users=request.user)

    spoolno_queryset = SpoolInfo.objects.filter(dwgno__in=dwgno_queryset)
    jointno_queryset = JointInfo.objects.filter(dwgno__in=dwgno_queryset)

    dwgno_id = request.GET.get('dwgno')
    spoolno_id = request.GET.get('spoolno')
    jointno_id = request.GET.get('jointno')

    if request.method == 'POST':
        form = FitupInfoForm(request.POST)
        form.fields['dwgno'].queryset = dwgno_queryset
        form.fields['spoolno'].queryset = spoolno_queryset
        form.fields['jointno'].queryset = jointno_queryset
        if form.is_valid():
            fitupinfo = form.save(commit=False)
            fitupinfo.created_by = request.user
            fitupinfo.created_at = timezone.now()
            fitupinfo.user = request.user
            fitupinfo.save()
            return redirect('fitupinfo_list')
    else:
        form = FitupInfoForm(initial={
            'dwgno': dwgno_id,
            'spoolno': spoolno_id,
            'jointno': jointno_id,
        })
        form.fields['dwgno'].queryset = dwgno_queryset
        form.fields['spoolno'].queryset = spoolno_queryset
        form.fields['jointno'].queryset = jointno_queryset

    return render(request, 'ppms/fitupinfo_form.html', {
        'form': form,
        # ไม่ต้องส่ง selected_project หรือ project
    })

# แก้ไขข้อมูล (Update)
@login_required
@permission_required('ppms.can_edit_fitupinfo', raise_exception=True)
def fitupinfo_update(request, pk):
    fitupinfo = get_object_or_404(FitupInfo, pk=pk)

    # ตรวจสอบสถานะ Approved - แต่อนุญาต superuser แก้ไขได้เสมอ
    if fitupinfo.fitup_sts == 'approved' and fitupinfo.approved_by != request.user and not request.user.is_superuser:
        return redirect('fitupinfo_list')  # หากไม่ใช่ผู้ Approved และไม่ใช่ superuser ให้กลับไปที่รายการ

    if request.method == 'POST':
        form = FitupInfoForm(request.POST, instance=fitupinfo)
        if form.is_valid():
            fitupinfo = form.save(commit=False)
            fitupinfo.updated_by = request.user
            fitupinfo.updated_at = timezone.now()
            form.save()
            # ส่งกลับไปยัง fitupinfo_list พร้อม project_id
            project_id = fitupinfo.dwgno.pjno.id
            return redirect(f"/drawings/fitupinfo/?project_id={project_id}")
    else:
        form = FitupInfoForm(instance=fitupinfo)

    return render(request, 'ppms/fitupinfo_form.html', {
        'form': form,
        'fitupinfo': fitupinfo,
    })

# ลบข้อมูล (Delete)
@login_required
@permission_required('ppms.can_delete_fitupinfo', raise_exception=True)
def fitupinfo_delete(request, pk):
    fitupinfo = get_object_or_404(FitupInfo, pk=pk)
    project_id = fitupinfo.dwgno.pjno.id  # เก็บ project_id ก่อนลบ
    if request.method == 'POST':
        fitupinfo.delete()
        # ส่งกลับไปยัง fitupinfo_list พร้อม project_id
        return redirect(f"/drawings/fitupinfo/?project_id={project_id}")
    return render(request, 'ppms/fitupinfo_confirm_delete.html', {'fitupinfo': fitupinfo})

from django.http import HttpResponseRedirect

@login_required
@permission_required('ppms.can_approve_fitupinfo', raise_exception=True)
def approve_fitupinfo(request, pk):
    fitupinfo = get_object_or_404(FitupInfo, pk=pk)
    fitupinfo.fitup_sts = 'approved'
    fitupinfo.approved_by = request.user  # บันทึกผู้ Approved
    fitupinfo.approved_at = timezone.now()  # ตั้งค่าวันที่ Approved เป็นปัจจุบัน
    fitupinfo.save()
    # กลับไปยังหน้าเดิม
    return HttpResponseRedirect(request.META.get('HTTP_REFERER', '/'))

@login_required
@permission_required('ppms.can_reject_fitupinfo', raise_exception=True)
def reject_fitupinfo(request, pk):
    fitupinfo = get_object_or_404(FitupInfo, pk=pk)
    fitupinfo.fitup_sts = 'rejected'  # เปลี่ยนสถานะเป็น Rejected
   
    fitupinfo.rejected_by = request.user  # บันทึกผู้ Reject
    fitupinfo.rejected_at = timezone.now()
    fitupinfo.save()
    # กลับไปยังหน้าเดิม
    return HttpResponseRedirect(request.META.get('HTTP_REFERER', '/'))



@login_required
@permission_required('ppms.can_export_fitupinfo', raise_exception=True)
def fitupinfo_export_csv(request):
    from crms.models import Crinfo  # ป้องกัน import วน
    if request.user.is_superuser or request.user.is_staff:
        queryset = FitupInfo.objects.all()
    else:
        projects = Pjinfo.objects.filter(status='approved', allowed_users=request.user)
        contractors = Crinfo.objects.filter(allowed_users=request.user)
        queryset = FitupInfo.objects.filter(
            dwgno__pjno__in=projects,
            dwgno__ctr__in=contractors
        )

    # Apply filters based on GET params
    selected_ids = request.GET.get('selected_ids', '')
    if selected_ids:
        id_list = [int(i) for i in selected_ids.split(',') if i.isdigit()]
        queryset = queryset.filter(id__in=id_list)
    else:
        # Apply other search filters if no specific selection
        project_id = request.GET.get('project_id')
        if project_id:
            queryset = queryset.filter(dwgno__pjno__id=project_id)
        
        search_dwgno = request.GET.get('search_dwgno', '').strip()
        search_jointno = request.GET.get('search_jointno', '').strip()
        search_fitup_sts = request.GET.get('search_fitup_sts', '')
        
        if search_dwgno:
            queryset = queryset.filter(dwgno__dwgno__icontains=search_dwgno)
        if search_jointno:
            queryset = queryset.filter(jointno__jointno__icontains=search_jointno)
        if search_fitup_sts:
            queryset = queryset.filter(fitup_sts=search_fitup_sts)

    # Add select_related for performance
    queryset = queryset.select_related('dwgno', 'dwgno__pjno', 'dwgno__ctr', 'spoolno', 'jointno')

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="fitupinfo_list.csv"'
    writer = csv.writer(response)
    writer.writerow([
        'ID',
        'Project No', 'Contractor', 'Drawing Number', 'Area Unit', 'PID No', 'Line No', 'Line Class', 'Sheet No', 'Rev No',
        'Spool Number', 'Joint Number', 'Heat 1', 'Heat 2', 'Status'
    ])
    for obj in queryset:
        dwg = obj.dwgno
        writer.writerow([
            obj.id,
            getattr(dwg.pjno, 'pjno', '') if dwg and dwg.pjno else '',
            f"{getattr(dwg.ctr, 'sub_con_no', '')} - {getattr(dwg.ctr, 'sub_con_name', '')}" if dwg and dwg.ctr else '',
            getattr(dwg, 'dwgno', '') if dwg else '',
            getattr(dwg, 'areaUnit', '') if dwg else '',
            getattr(dwg, 'pidNo', '') if dwg else '',
            getattr(dwg, 'lineno', '') if dwg else '',
            getattr(dwg, 'lineclass', '') if dwg else '',
            getattr(dwg, 'shtno', '') if dwg else '',
            getattr(dwg, 'revno', '') if dwg else '',
            getattr(obj.spoolno, 'spoolno', ''),
            getattr(obj.jointno, 'jointno', ''),
            obj.mh1,
            obj.mh2,
            obj.fitup_sts,
        ])
    return response

@login_required
@permission_required('ppms.can_export_fitupinfo', raise_exception=True)
def fitupinfo_export_pdf(request):
    """
    Enhanced PDF export for FIT-UP Information with professional formatting
    """
    import io
    import os
    import logging
    from datetime import datetime
    from django.conf import settings
    from django.http import HttpResponse
    from crms.models import Crinfo
    from .models import FitupInfo  # Add missing import
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch, cm, mm
    
    # Initialize current_time at the beginning
    current_time = datetime.now()

    logger = logging.getLogger(__name__)

    try:
        # Permission-based queryset filtering
        if request.user.is_superuser or request.user.is_staff:
            queryset = FitupInfo.objects.all()
        else:
            projects = Pjinfo.objects.filter(status='approved', allowed_users=request.user)
            contractors = Crinfo.objects.filter(allowed_users=request.user)
            queryset = FitupInfo.objects.filter(
                dwgno__pjno__in=projects,
                dwgno__ctr__in=contractors
            )

        # Apply filters based on GET parameters
        selected_ids = request.GET.get('selected_ids', '')
        project_name = ''
        contractor_name = ''
        
        # Initialize all search variables at the beginning with safe defaults
        project_id = request.GET.get('project_id', '')
        contractor_id = request.GET.get('contractor_id', '')
        search_dwgno = request.GET.get('search_dwgno', '').strip()
        search_jointno = request.GET.get('search_jointno', '').strip()
        search_fitup_sts = request.GET.get('search_fitup_sts', '')
        
        if selected_ids and selected_ids.strip():
            try:
                id_list = []
                for i in selected_ids.split(','):
                    if i.strip() and i.strip().isdigit():
                        id_list.append(int(i.strip()))
                if id_list:
                    queryset = queryset.filter(id__in=id_list)
            except (ValueError, TypeError, AttributeError):
                logger.warning("Invalid selected_ids format")
                pass
        else:
            # Apply search filters with safe type checking
            if project_id and project_id.strip():
                try:
                    project_id_int = int(project_id)
                    project_obj = Pjinfo.objects.get(id=project_id_int)
                    project_name = f"Project: {project_obj.pjno}"
                    queryset = queryset.filter(dwgno__pjno__id=project_id_int)
                except (ValueError, TypeError, Pjinfo.DoesNotExist):
                    pass
                    
            if contractor_id and contractor_id.strip():
                try:
                    contractor_id_int = int(contractor_id)
                    contractor_obj = Crinfo.objects.get(id=contractor_id_int)
                    contractor_name = f"Contractor: {contractor_obj.sub_con_no} - {contractor_obj.sub_con_name}"
                    queryset = queryset.filter(dwgno__ctr__id=contractor_id_int)
                except (ValueError, TypeError, Crinfo.DoesNotExist):
                    pass
            
            if search_dwgno:
                queryset = queryset.filter(dwgno__dwgno__icontains=search_dwgno)
            if search_jointno:
                queryset = queryset.filter(jointno__jointno__icontains=search_jointno)
            if search_fitup_sts:
                queryset = queryset.filter(fitup_sts=search_fitup_sts)

        # Optimize database queries
        queryset = queryset.select_related(
            'dwgno', 'dwgno__pjno', 'dwgno__ctr', 
            'spoolno', 'jointno', 'approved_by', 'rejected_by'
        ).order_by('dwgno__dwgno', 'spoolno__spoolno', 'jointno__jointno')

        total_records = queryset.count()
        
        # Handle empty queryset
        if total_records == 0:
            # Create empty PDF with message
            response = HttpResponse(content_type='application/pdf')
            response['Content-Disposition'] = 'attachment; filename="fitupinfo_no_data.pdf"'
            
            buffer = io.BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=1*cm, bottomMargin=1*cm)
            elements = []
            styles = getSampleStyleSheet()
            
            no_data_msg = Paragraph("No FIT-UP information records found matching your criteria.", styles['Heading2'])
            elements.append(no_data_msg)
            
            doc.build(elements)
            pdf = buffer.getvalue()
            buffer.close()
            response.write(pdf)
            return response

        # Create PDF response
        response = HttpResponse(content_type='application/pdf')
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"fitupinfo_report_{timestamp}.pdf"
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        
        # Create PDF document with custom page size and margins
        doc = SimpleDocTemplate(
            response, 
            pagesize=A4,
            rightMargin=0.5*inch,
            leftMargin=0.5*inch,
            topMargin=1*cm,
            bottomMargin=0.6*inch
        )
        
        elements = []
        
        # Define custom styles
        styles = getSampleStyleSheet()
        
        # Company header style
        company_style = ParagraphStyle(
            'CompanyHeader',
            parent=styles['Normal'],
            fontSize=10,
            textColor=colors.black,
            alignment=1,  # Center
            spaceAfter=5,
        )
        
        # Title style
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            textColor=colors.darkblue,
            spaceAfter=5,
            alignment=1,  # Center
            fontName='Helvetica-Bold'
        )
        
        # Subtitle style
        subtitle_style = ParagraphStyle(
            'SubTitle',
            parent=styles['Normal'],
            fontSize=12,
            textColor=colors.black,
            spaceAfter=20,
            alignment=1,  # Center
        )
        
        # Info style
        info_style = ParagraphStyle(
            'InfoStyle',
            parent=styles['Normal'],
            fontSize=10,
            textColor=colors.black,
            spaceAfter=10,
            alignment=0,  # Left
        )

        # โหลดโลโก้
        logo_path = os.path.join(settings.BASE_DIR, 'static', 'images', 'oneteam.png')
        
        # Debug: แสดง path ที่กำลังหา
        logger.info(f"Looking for logo at: {logo_path}")
        logger.info(f"Logo file exists: {os.path.exists(logo_path)}")
        
        # สร้าง header พร้อมโลโก้ด้านหน้า title
        try:
            logger.info("Creating header with logo beside title")
            
            # สร้าง header แบบมีโลโก้ด้านหน้า title ในแถวเดียวกัน ใกล้กันมากขึ้น
            if os.path.exists(logo_path):
                from reportlab.platypus import Image
                logo_img = Image(logo_path, width=0.8*inch, height=0.4*inch)  # ขนาดเล็กลง
                header_table_data = [
                    [logo_img, Paragraph("DAILY FIT-UP REPORT", title_style)]  # Logo และ Title ในแถวเดียวกัน
                ]
                header_colwidths = [20, 500]  # ลดความกว้างโลโก้และเพิ่มพื้นที่ตรงกลาง: โลโก้ 120pt, title 250pt
                logger.info("Header created successfully with logo beside title")
            else:
                # ถ้าไม่มีโลโก้ ใส่แค่ title
                header_table_data = [[Paragraph("DAILY FIT-UP REPORT", title_style)]]
                header_colwidths = [530]  # ใช้ความกว้างที่สมดุล
                logger.info("Logo not found, creating header with title only")
                
            
            
        except Exception as e:
            logger.error(f"Header creation failed: {str(e)}")
            # ถ้าเกิดข้อผิดพลาด ใส่แค่ title
            header_table_data = [[Paragraph("DAILY FIT-UP REPORT", title_style)]]
            header_colwidths = [780]
            logger.info("Creating fallback header without logo")
        
        header_table = Table(header_table_data, colWidths=header_colwidths)
        
        # ตั้งค่า TableStyle สำหรับ header พร้อมโลโก้ด้านข้าง title - ปรับให้อยู่ตรงกลางมากขึ้น
        if len(header_table_data[0]) == 2:  # มีโลโก้ด้านข้าง title
            header_table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (0, 0), 'CENTER'),   # Logo กลาง
                ('ALIGN', (1, 0), (1, 0), 'CENTER'),   # Title กลางด้วย
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'), # ทั้งคู่อยู่ระดับเดียวกัน
                ('TOPPADDING', (0, 0), (-1, -1), 20),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 20),
                ('LEFTPADDING', (0, 0), (-1, -1), 50),  # เพิ่ม padding ซ้าย เพื่อดันให้เข้ากลางมากขึ้น
                ('RIGHTPADDING', (0, 0), (-1, -1), 50), # เพิ่ม padding ขวา เพื่อให้สมดุล
            ]))
        else:  # ไม่มีโลโก้
            header_table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (0, 0), 'CENTER'),   # Title กลาง
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('TOPPADDING', (0, 0), (-1, -1), 20),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 20),
            ]))

        elements.append(header_table)
        elements.append(Spacer(1, 10))
        
        # Create project information header table
        # Get project and contractor information from the first record
        first_obj = queryset.first() if queryset.exists() else None
        if first_obj:
            project_obj = first_obj.dwgno.pjno if first_obj.dwgno else None
            contractor_obj = first_obj.dwgno.ctr if first_obj.dwgno else None
        else:
            project_obj = None
            contractor_obj = None
        
        # Create header information table
        header_table_data = []
        
        # Get data from project and contractor objects with safe defaults
        client_name = getattr(project_obj, 'client', None) if project_obj else None
        if not client_name:
            client_name = 'PTT Global Chemical Public Company Limited'
        
        contractor_name_display = ''
        if contractor_obj and hasattr(contractor_obj, 'sub_con_name'):
            contractor_name_display = getattr(contractor_obj, 'sub_con_name', '')
        if not contractor_name_display:
            contractor_name_display = 'GC Maintenance and Engineering Co., Ltd.'
        
        project_name_display = ''
        if project_obj and hasattr(project_obj, 'pjname'):
            project_name_display = getattr(project_obj, 'pjname', '')
        if not project_name_display:
            project_name_display = 'EGF Utilization & Integration With Olefins Plant GC2 (OLE4 ORP) Project'
        
        project_no_display = ''
        if project_obj and hasattr(project_obj, 'pjno'):
            project_no_display = getattr(project_obj, 'pjno', '')
        if not project_no_display:
            project_no_display = 'SH-20-22009-01'
        
        # Get weld location information from JointInfo table
        weld_location = 'ACE Shop'  # Default value
        if first_obj and hasattr(first_obj, 'jointno') and first_obj.jointno:
            joint_weld_location = getattr(first_obj.jointno, 'weld_location', None)
            # Use weld_location from JointInfo if it exists and is not the default placeholder
            if joint_weld_location and joint_weld_location != '----------':
                weld_location = joint_weld_location
        
        # Create paragraph style for wrapping text
        wrap_style = ParagraphStyle(
            'WrapStyle',
            parent=styles['Normal'],
            fontSize=9,
            textColor=colors.black,
            alignment=0,  # Left align
            leftIndent=0,
            rightIndent=0,
        )
        
        # Create 4-column table structure with Paragraph objects for text wrapping
        # Row 1: Client and Contractor
        header_table_data.append([
            'Client:', Paragraph(client_name, wrap_style),
            'Contractor:', Paragraph(contractor_name_display, wrap_style)
        ])
        
        # Row 2: Project Name and Weld Location  
        header_table_data.append([
            'Project Name:', Paragraph(project_name_display, wrap_style),
            'Fit-Up Location:', Paragraph(weld_location, wrap_style)
        ])
        
        # Row 3: Project No. and Fit-Up Date
        header_table_data.append([
            'Project No.:', Paragraph(project_no_display, wrap_style),
            'Report Date:', Paragraph(current_time.strftime('%d/%m/%Y'), wrap_style)
        ])
        
        # Create the header table with 4 columns - flexible widths based on content
        header_table = Table(header_table_data, colWidths=[1.2*inch, 2.8*inch, 1.4*inch, 2.6*inch])
        header_table.setStyle(TableStyle([
            # Overall table styling - removed FONTNAME and FONTSIZE for paragraphs 
            ('ALIGN', (0, 0), (0, -1), 'LEFT'),  # First column (labels) left align
            ('ALIGN', (1, 0), (1, -1), 'LEFT'),  # Second column (values) left align
            ('ALIGN', (2, 0), (2, -1), 'LEFT'),  # Third column (labels) left align
            ('ALIGN', (3, 0), (3, -1), 'LEFT'),  # Fourth column (values) left align
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),  # Top align for better text wrapping
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
            ('RIGHTPADDING', (0, 0), (-1, -1), 8),
            
            # Grid and borders
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('LINEWIDTH', (0, 0), (-1, -1), 1),
            
            # Header labels styling (bold) - apply to label columns only
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),  # Column 1 labels
            ('FONTNAME', (2, 0), (2, -1), 'Helvetica-Bold'),  # Column 3 labels
            ('FONTSIZE', (0, 0), (0, -1), 9),  # Column 1 labels font size
            ('FONTSIZE', (2, 0), (2, -1), 9),  # Column 3 labels font size
        ]))
        
        elements.append(header_table)
        elements.append(Spacer(1, 5))
        
        # Filter information (keep existing filter info if needed)
        filter_info = []
        if project_name and not project_obj:  # Only show if we got it from search filters
            filter_info.append(project_name)
        if contractor_name and not contractor_obj:  # Only show if we got it from search filters
            filter_info.append(contractor_name)
        if search_dwgno:
            filter_info.append(f"Drawing No: {search_dwgno}")
        if search_jointno:
            filter_info.append(f"Joint No: {search_jointno}")
        if search_fitup_sts:
            filter_info.append(f"Status: {search_fitup_sts}")
            
        if filter_info:
            subtitle = Paragraph(" | ".join(filter_info), subtitle_style)
            elements.append(subtitle)
        
        
        
        # Prepare table data
        data = []
        
        # Create header style for text wrapping
        header_wrap_style = ParagraphStyle(
            'HeaderWrapStyle',
            parent=styles['Normal'],
            fontSize=9,
            textColor=colors.whitesmoke,
            alignment=1,  # Center align
            fontName='Helvetica-Bold',
            leftIndent=0,
            rightIndent=0,
        )
        
        # Enhanced header with better column names using Paragraph objects for text wrapping
        headers = [
            Paragraph('No.', header_wrap_style), 
            Paragraph('Drawing No.', header_wrap_style), 
            Paragraph('Spool No.', header_wrap_style),
            Paragraph('Sheet No.', header_wrap_style), 
            Paragraph('Rev No.', header_wrap_style), 
            Paragraph('Joint No.', header_wrap_style),
            Paragraph('Size', header_wrap_style),
            Paragraph('Sch', header_wrap_style),
            Paragraph('Thk', header_wrap_style),
            Paragraph('Mats', header_wrap_style), 
            Paragraph('Heat 1', header_wrap_style), 
            Paragraph('Heat 2', header_wrap_style),
        ]
        data.append(headers)
        
        # Data rows with enhanced formatting
        row_number = 1
        queryset_list = list(queryset)  # Convert once for efficiency
        for obj in queryset_list:
            dwg = obj.dwgno
            
            # Create paragraph style for data cells (smaller font than wrap_style)
            data_wrap_style = ParagraphStyle(
                'DataWrapStyle',
                parent=styles['Normal'],
                fontSize=8,
                textColor=colors.black,
                alignment=1,  # Center align
                leftIndent=0,
                rightIndent=0,
            )
            
            # Safe handling of numeric values that might be None with improved error handling
            joint_size = getattr(obj.jointno, 'size', None) if obj.jointno else None
            size_text = ''
            if joint_size is not None:
                try:
                    if isinstance(joint_size, (int, float)):
                        size_text = f"{float(joint_size):.2f}"
                    elif isinstance(joint_size, str) and joint_size.strip():
                        size_text = f"{float(joint_size):.2f}"
                    else:
                        size_text = str(joint_size) if joint_size else ''
                except (ValueError, TypeError):
                    size_text = str(joint_size) if joint_size else ''

            joint_wallthk = getattr(obj.jointno, 'wallthk', None) if obj.jointno else None
            wallthk_text = ''
            if joint_wallthk is not None:
                try:
                    if isinstance(joint_wallthk, (int, float)):
                        wallthk_text = f"{float(joint_wallthk):.2f}"
                    elif isinstance(joint_wallthk, str) and joint_wallthk.strip():
                        wallthk_text = f"{float(joint_wallthk):.2f}"
                    else:
                        wallthk_text = str(joint_wallthk) if joint_wallthk else ''
                except (ValueError, TypeError):
                    wallthk_text = str(joint_wallthk) if joint_wallthk else ''
            
            joint_sch = getattr(obj.jointno, 'sch', None) if obj.jointno else None
            sch_text = str(joint_sch) if joint_sch is not None else ''
            
            joint_matsgrade = getattr(obj.jointno, 'matsgrade', None) if obj.jointno else None
            matsgrade_text = str(joint_matsgrade) if joint_matsgrade is not None else ''
            
            # Safe handling of mh1 and mh2 values
            mh1_text = str(obj.mh1) if obj.mh1 is not None else ''
            mh2_text = str(obj.mh2) if obj.mh2 is not None else ''
            
            row_data = [
                Paragraph(str(row_number), data_wrap_style),
                Paragraph(getattr(dwg, 'dwgno', '') if dwg else '', data_wrap_style),
                Paragraph(getattr(obj.spoolno, 'spoolno', '') if obj.spoolno else '', data_wrap_style),
                Paragraph(getattr(dwg, 'shtno', '') if dwg else '', data_wrap_style),
                Paragraph(getattr(dwg, 'revno', '') if dwg else '', data_wrap_style),
                Paragraph(getattr(obj.jointno, 'jointno', '') if obj.jointno else '', data_wrap_style),
                Paragraph(size_text, data_wrap_style),
                Paragraph(sch_text, data_wrap_style),
                Paragraph(wallthk_text, data_wrap_style),
                Paragraph(matsgrade_text, data_wrap_style),
                Paragraph(mh1_text, data_wrap_style),
                Paragraph(mh2_text, data_wrap_style),
            ]
            
            data.append(row_data)
            row_number += 1
        
        # Create table with dynamic column widths optimized for portrait orientation
        col_widths = [1*cm, 5*cm, 1.5*cm, 1.3*cm, 1.2*cm, 1.2*cm, 1.5*cm, 1.2*cm, 1.5*cm, 2*cm, 1.5*cm, 1.5*cm]
        
        table = Table(data, colWidths=col_widths, repeatRows=1)
        
        # Enhanced table styling
        table_style = TableStyle([
            # Header styling
            ('BACKGROUND', (0, 0), (-1, 0), colors.Color(0.2, 0.4, 0.6)),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('TOPPADDING', (0, 0), (-1, 0), 8),
            
            # Data rows styling - removed FONTNAME and FONTSIZE since using Paragraph objects
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.Color(0.95, 0.95, 0.95), colors.white]),
            ('TOPPADDING', (0, 1), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 4),
            
            # Grid styling
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('LINEBELOW', (0, 0), (-1, 0), 2, colors.Color(0.2, 0.4, 0.6)),
        ])
        
        # Apply conditional row formatting based on approval status
        for i, obj in enumerate(queryset_list, 1):  # Start from 1 to skip header
            if obj.fitup_sts == 'approved':
                table_style.add('ROWBACKGROUNDS', (0, i), (-1, i), [colors.Color(0.9, 1.0, 0.9)])
            elif obj.fitup_sts == 'rejected':
                table_style.add('ROWBACKGROUNDS', (0, i), (-1, i), [colors.Color(1.0, 0.9, 0.9)])
            elif obj.fitup_sts == 'pending':
                table_style.add('ROWBACKGROUNDS', (0, i), (-1, i), [colors.Color(1.0, 1.0, 0.9)])
        
        table.setStyle(table_style)
        elements.append(table)
        
       
        
        # Add signature table footer with 3mm spacing
        elements.append(Spacer(1, 3*mm))  # 3 มิลลิเมตรระยะห่าง
        
        # Create signature header style for smaller text
        signature_header_style = ParagraphStyle(
            'SignatureHeaderStyle',
            parent=styles['Normal'],
            fontSize=8,
            textColor=colors.black,
            alignment=1,  # Center align
            fontName='Helvetica-Bold',
            leftIndent=0,
            rightIndent=0,
        )
        
        # Create signature label style for smaller text
        signature_label_style = ParagraphStyle(
            'SignatureLabelStyle',
            parent=styles['Normal'],
            fontSize=8,
            textColor=colors.black,
            alignment=0,  # Left align
            fontName='Helvetica-Bold',
            leftIndent=0,
            rightIndent=0,
        )
        
        # Create center wrap style for company names
        center_wrap_style = ParagraphStyle(
            'CenterWrapStyle',
            parent=styles['Normal'],
            fontSize=9,
            textColor=colors.black,
            alignment=1,  # Center align
            leftIndent=0,
            rightIndent=0,
        )
        
        # Create signature table data
        signature_table_data = [
            ['', 
             Paragraph('INSPECTED BY', signature_header_style), 
             Paragraph('REVIEWED / APPROVED BY', signature_header_style), 
             Paragraph('WITNESSED / APPROVED BY', signature_header_style)],
            [Paragraph('COMPANY', signature_label_style), Paragraph(contractor_name_display, center_wrap_style), '', Paragraph(client_name, center_wrap_style)],
            [Paragraph('SIGNATURE', signature_label_style), '', '', ''],
            [Paragraph('NAME', signature_label_style), '', '', ''],
            [Paragraph('DATE', signature_label_style), '', '', '']
        ]
        
        # Create signature table with appropriate column widths
        signature_col_widths = [4*cm, 5.5*cm, 5.5*cm, 5.5*cm]  # Adjust widths as needed
        signature_table = Table(signature_table_data, colWidths=signature_col_widths)
        
        # Style the signature table
        signature_table_style = TableStyle([
            # Header row styling - white background
            ('BACKGROUND', (1, 0), (-1, 0), colors.white),
            ('TEXTCOLOR', (1, 0), (-1, 0), colors.black),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            
            # First column (labels) styling - white background
            ('BACKGROUND', (0, 1), (0, -1), colors.white),
            ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
            ('ALIGN', (0, 1), (0, -1), 'LEFT'),
            
            # All data cells white background
            ('BACKGROUND', (1, 1), (-1, -1), colors.white),
            
            # Cell padding
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('LEFTPADDING', (0, 0), (-1, -1), 6),
            ('RIGHTPADDING', (0, 0), (-1, -1), 6),
            
            # Grid and borders
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('LINEWIDTH', (0, 0), (-1, -1), 1),
        ])
        
        signature_table.setStyle(signature_table_style)
        elements.append(signature_table)
        
        # Build PDF
        doc.build(elements)
        
        logger.info(f"PDF export completed successfully for user {request.user.username}, {total_records} records")
        return response
        
    except Exception as e:
        logger.error(f"Error in fitupinfo_export_pdf: {str(e)}")
        # Return error response
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="fitupinfo_error.pdf"'
        
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        elements = []
        styles = getSampleStyleSheet()
        
        error_msg = Paragraph(f"Error generating PDF report: {str(e)}", styles['Heading2'])
        elements.append(error_msg)
        
        doc.build(elements)
        pdf = buffer.getvalue()
        buffer.close()
        response.write(pdf)
        return response

#========================================================================================================================
# PPMS - Weld Info Views    


from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, permission_required
from django.core.paginator import Paginator
from .models import WeldInfo
from .forms import WeldInfoForm
from spms.models import WelderInfo
from django.contrib import messages
from crms.models import Crinfo

# แสดงรายการข้อมูล (Read)
@login_required
@permission_required('ppms.can_view_weldinfo', raise_exception=True)
def weldinfo_list(request):
    from crms.models import Crinfo  # Import here to avoid circular import

    # Filter projects and contractors by user permission
    if request.user.is_superuser or request.user.is_staff:
        projects = Pjinfo.objects.filter(status='approved')
        contractors = Crinfo.objects.all()
        weldinfos = WeldInfo.objects.all().select_related('dwgno', 'dwgno__ctr', 'dwgno__pjno', 'spoolno', 'jointno')
    else:
        projects = Pjinfo.objects.filter(status='approved', allowed_users=request.user)
        contractors = Crinfo.objects.filter(allowed_users=request.user)
        weldinfos = WeldInfo.objects.filter(
            dwgno__pjno__in=projects,
            dwgno__ctr__in=contractors
        ).select_related('dwgno', 'dwgno__ctr', 'dwgno__pjno', 'spoolno', 'jointno')

    project_id = request.GET.get('project_id')
    contractor_id = request.GET.get('contractor_id')
    search_dwgno = request.GET.get('search_dwgno', '').strip()
    search_jointno = request.GET.get('search_jointno', '').strip()
    search_weld_sts = request.GET.get('search_weld_sts', '')
    search_welding_date_from = request.GET.get('search_welding_date_from', '').strip()
    search_welding_date_to = request.GET.get('search_welding_date_to', '').strip()

    selected_project = None
    selected_contractor = None
    unique_contractors = None

    if project_id:
        if request.user.is_superuser or request.user.is_staff:
            selected_project = get_object_or_404(Pjinfo, id=project_id, status='approved')
        else:
            selected_project = get_object_or_404(Pjinfo, id=project_id, status='approved', allowed_users=request.user)
        weldinfos = weldinfos.filter(dwgno__pjno=selected_project)

        # Prepare unique_contractors for the selected project (for superuser/staff)
        if request.user.is_superuser or request.user.is_staff:
            # All contractors with drawings in this project
            unique_contractors = Crinfo.objects.filter(
                dwginfo__pjno=selected_project
            ).distinct()
        else:
            # Only contractors the user is allowed to see
            unique_contractors = Crinfo.objects.filter(
                dwginfo__pjno=selected_project,
                allowed_users=request.user
            ).distinct()

    if contractor_id:
        if request.user.is_superuser or request.user.is_staff:
            selected_contractor = get_object_or_404(Crinfo, id=contractor_id)
        else:
            selected_contractor = get_object_or_404(Crinfo, id=contractor_id, allowed_users=request.user)
        weldinfos = weldinfos.filter(dwgno__ctr=selected_contractor)

    if search_dwgno:
        weldinfos = weldinfos.filter(dwgno__dwgno__icontains=search_dwgno)
    if search_jointno:
        weldinfos = weldinfos.filter(jointno__jointno__icontains=search_jointno)
    if search_weld_sts:
        weldinfos = weldinfos.filter(weld_sts=search_weld_sts)
    
    # Filter by welding date range
    if search_welding_date_from:
        try:
            from datetime import datetime
            date_from = datetime.strptime(search_welding_date_from, '%Y-%m-%d').date()
            weldinfos = weldinfos.filter(welding_date__gte=date_from)
        except ValueError:
            pass  # Invalid date format, ignore filter
            
    if search_welding_date_to:
        try:
            from datetime import datetime
            date_to = datetime.strptime(search_welding_date_to, '%Y-%m-%d').date()
            weldinfos = weldinfos.filter(welding_date__lte=date_to)
        except ValueError:
            pass  # Invalid date format, ignore filter

    paginator = Paginator(weldinfos, 8)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'ppms/weldinfo_list.html', {
        'projects': projects,
        'contractors': contractors,
        'unique_contractors': unique_contractors,
        'weldinfos': page_obj.object_list,
        'page_obj': page_obj,
        'selected_project': selected_project,
        'selected_contractor': selected_contractor,
        'search_dwgno': search_dwgno,
        'search_jointno': search_jointno,
        'search_weld_sts': search_weld_sts,
        'search_welding_date_from': search_welding_date_from,
        'search_welding_date_to': search_welding_date_to,
        'show_contractor': True,  # For template to display contractor info after project
    })


@login_required
@permission_required('ppms.can_add_weldinfo', raise_exception=True)
def weldinfo_create(request):
    fitupinfo_id = request.GET.get('fitupinfo_id')
    fitupinfo = get_object_or_404(FitupInfo, id=fitupinfo_id)

    # ดึง project และ contractor จาก fitupinfo
    project = fitupinfo.dwgno.pjno if fitupinfo.dwgno else None
    contractor = fitupinfo.dwgno.ctr if fitupinfo.dwgno else None

    if request.method == 'POST':
        form = WeldInfoForm(request.POST, project=project, contractor=contractor)
        if form.is_valid():
            weldinfo = form.save(commit=False)
            weldinfo.user = request.user
            weldinfo.created_by = request.user
            weldinfo.created_at = timezone.now()

            # ตรวจสอบสถานะของโปรเจ็กต์
            if weldinfo.dwgno.pjno.status != 'approved':
                messages.error(request, "The project must be approved before adding WeldInfo.")
                return redirect('weldinfo_list')

            # ตรวจสอบว่า welder_no ตรงกับโปรเจ็กต์และสถานะ approved
            if not WelderInfo.objects.filter(
                    id=weldinfo.welder_no1.id,
                    crid__pjno=weldinfo.dwgno.pjno,
                    wd_sts='approved'
                ).exists():
                messages.error(request, "The selected Welder Number does not belong to the project or is not approved.")
                return redirect('weldinfo_list')
            weldinfo.save()
            messages.success(request, "WeldInfo created successfully.")
            return redirect('weldinfo_list')
    else:
        form = WeldInfoForm(
            initial={
                'dwgno': fitupinfo.dwgno if fitupinfo.dwgno else None,
                'spoolno': fitupinfo.spoolno if fitupinfo.spoolno else None,
                'jointno': fitupinfo.jointno if fitupinfo.jointno else None,
                'welding_date': timezone.now().date(),
                'welding_VTdate': timezone.now().date(),
            },
            project=project,
            contractor=contractor
        )

    return render(request, 'ppms/weldinfo_form.html', {
        'form': form,
        'fitupinfo': fitupinfo,
    })

 
# แก้ไขข้อมูล (Update)
@login_required
@permission_required('ppms.can_edit_weldinfo', raise_exception=True)
def weldinfo_update(request, pk):
    weldinfo = get_object_or_404(WeldInfo, pk=pk)
    if request.method == 'POST':
        form = WeldInfoForm(request.POST, instance=weldinfo)
        if form.is_valid():
            weldinfo = form.save(commit=False)
            weldinfo.updated_by = request.user
            weldinfo.updated_at = timezone.now()
            weldinfo.save()
            return redirect('weldinfo_list')
        # ถ้า form ไม่ valid ให้ return form เดิม
    else:
        form = WeldInfoForm(instance=weldinfo)
        welders = WelderInfo.objects.filter(
            crid__pjno=weldinfo.dwgno.pjno,
            wd_sts='approved'
        )
        form.fields['welder_no1'].queryset = welders
        form.fields['welder_no2'].queryset = welders
        form.fields['welder_no3'].queryset = welders
        form.fields['welder_no4'].queryset = welders

    # return form เสมอ (ทั้งกรณี GET และ POST ที่ form ไม่ valid)
    return render(request, 'ppms/weldinfo_form.html', {'form': form})

# ลบข้อมูล (Delete)
@login_required
@permission_required('ppms.can_delete_weldinfo', raise_exception=True)
def weldinfo_delete(request, pk):
    weldinfo = get_object_or_404(WeldInfo, pk=pk)
    if request.method == 'POST':
        weldinfo.delete()
        messages.success(request, f"WeldInfo {weldinfo.id} has been deleted.")
        # กลับไปยังหน้าเดิม
        return redirect(request.META.get('HTTP_REFERER', '/'))
    return render(request, 'ppms/weldinfo_confirm_delete.html', {'weldinfo': weldinfo})



@login_required
@permission_required('ppms.can_approve_weldinfo', raise_exception=True)
def weldinfo_approve(request, pk):
    weldinfo = get_object_or_404(WeldInfo, pk=pk)

    if weldinfo.weld_sts == 'waiting for approval':  # ตรวจสอบสถานะก่อนเปลี่ยน
        weldinfo.weld_sts = 'approved'
        weldinfo.approved_by = request.user  # บันทึกผู้ Approved
        weldinfo.approved_at = timezone.now()  # ตั้งค่าวันที่ Approved เป็นปัจจุบัน
        weldinfo.save()
        messages.success(request, f"WeldInfo {weldinfo.id} has been approved.")
    else:
        messages.error(request, "Only waiting for approval weld information can be approved.")

    # กลับไปยังหน้าเดิม
    return redirect(request.META.get('HTTP_REFERER', '/'))
 

@login_required
@permission_required('ppms.can_reject_weldinfo', raise_exception=True)
def weldinfo_reject(request, pk):
    weldinfo = get_object_or_404(WeldInfo, pk=pk)

    if weldinfo.weld_sts == 'waiting for approval':  # ตรวจสอบสถานะก่อนเปลี่ยน
        weldinfo.weld_sts = 'rejected'
        weldinfo.rejected_by = request.user  # บันทึกผู้ Reject
        weldinfo.rejected_at = timezone.now()  # ตั้งค่าวันที่ Reject เป็นปัจจุบัน
        weldinfo.save()
        messages.success(request, f"WeldInfo {weldinfo.id} has been rejected.")
    else:
        messages.error(request, "Only waiting for approval weld information can be rejected.")

    # กลับไปยังหน้าเดิม
    return redirect(request.META.get('HTTP_REFERER', '/'))



@login_required
@permission_required('ppms.can_export_weldinfo', raise_exception=True)
def weldinfo_export_csv(request):
    """
    CSV export for Weld Information
    """
    from crms.models import Crinfo
    
    # Get filter parameters
    selected_ids = request.GET.get('selected_ids', '')
    project_id = request.GET.get('project_id')
    contractor_id = request.GET.get('contractor_id')
    search_dwgno = request.GET.get('search_dwgno', '').strip()
    search_jointno = request.GET.get('search_jointno', '').strip()
    search_weld_sts = request.GET.get('search_weld_sts', '')
    search_welding_date_from = request.GET.get('search_welding_date_from', '').strip()
    search_welding_date_to = request.GET.get('search_welding_date_to', '').strip()
    
    if selected_ids:
        # Handle selected specific records
        try:
            selected_ids_list = [int(i.strip()) for i in selected_ids.split(',') if i.strip()]
            if selected_ids_list:
                queryset = WeldInfo.objects.filter(id__in=selected_ids_list)
            else:
                queryset = WeldInfo.objects.none()
        except (ValueError, TypeError):
            queryset = WeldInfo.objects.none()
    else:
        # Apply filters based on user permissions
        if request.user.is_superuser or request.user.is_staff:
            queryset = WeldInfo.objects.all()
        else:
            # Filter by user's allowed projects
            user_projects = Pjinfo.objects.filter(allowed_users=request.user, status='approved')
            user_contractors = Crinfo.objects.filter(allowed_users=request.user)
            queryset = WeldInfo.objects.filter(
                dwgno__pjno__in=user_projects,
                dwgno__ctr__in=user_contractors
            )
        
        # Apply additional filters
        if project_id:
            queryset = queryset.filter(dwgno__pjno=project_id)
        if contractor_id:
            queryset = queryset.filter(dwgno__ctr=contractor_id)
        if search_dwgno:
            queryset = queryset.filter(dwgno__dwgno__icontains=search_dwgno)
        if search_jointno:
            queryset = queryset.filter(jointno__jointno__icontains=search_jointno)
        if search_weld_sts:
            queryset = queryset.filter(weld_sts=search_weld_sts)
            
        # Filter by welding date range
        if search_welding_date_from:
            try:
                from datetime import datetime
                date_from = datetime.strptime(search_welding_date_from, '%Y-%m-%d').date()
                queryset = queryset.filter(welding_date__gte=date_from)
            except ValueError:
                pass  # Invalid date format, ignore filter
                
        if search_welding_date_to:
            try:
                from datetime import datetime
                date_to = datetime.strptime(search_welding_date_to, '%Y-%m-%d').date()
                queryset = queryset.filter(welding_date__lte=date_to)
            except ValueError:
                pass  # Invalid date format, ignore filter

    # Add select_related for performance
    queryset = queryset.select_related(
        'dwgno', 'dwgno__pjno', 'dwgno__ctr', 
        'spoolno', 'jointno', 'welder_no1', 'welder_no2', 'welder_no3', 'welder_no4'
    )

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="weldinfo_list.csv"'
    writer = csv.writer(response)
    writer.writerow([
        'ID',
        'Project No', 'Contractor', 'Drawing Number', 'Area Unit', 'PID No', 'Line No', 'Line Class', 'Sheet No', 'Rev No',
        'Spool Number', 'Joint Number',
        'Welder 1', 'Degree of Weld 1',
        'Welder 2', 'Degree of Weld 2',
        'Welder 3', 'Degree of Weld 3',
        'Welder 4', 'Degree of Weld 4',
        'Welding Date', 'VT Date', 'Status'
    ])
    for obj in queryset:
        dwg = obj.dwgno
        writer.writerow([
            obj.id,
            getattr(dwg.pjno, 'pjno', '') if dwg and dwg.pjno else '',
            f"{getattr(dwg.ctr, 'sub_con_no', '')} - {getattr(dwg.ctr, 'sub_con_name', '')}" if dwg and dwg.ctr else '',
            getattr(dwg, 'dwgno', '') if dwg else '',
            getattr(dwg, 'areaUnit', '') if dwg else '',
            getattr(dwg, 'pidNo', '') if dwg else '',
            getattr(dwg, 'lineno', '') if dwg else '',
            getattr(dwg, 'lineclass', '') if dwg else '',
            getattr(dwg, 'shtno', '') if dwg else '',
            getattr(dwg, 'revno', '') if dwg else '',
            getattr(obj.spoolno, 'spoolno', ''),
            getattr(obj.jointno, 'jointno', ''),
            str(obj.welder_no1) if obj.welder_no1 else '',
            obj.deg_of_weld1,
            str(obj.welder_no2) if obj.welder_no2 else '',
            obj.deg_of_weld2,
            str(obj.welder_no3) if obj.welder_no3 else '',
            obj.deg_of_weld3,
            str(obj.welder_no4) if obj.welder_no4 else '',
            obj.deg_of_weld4,
            obj.welding_date,
            obj.welding_VTdate,
            obj.weld_sts,
        ])
    return response


@login_required
@permission_required('ppms.can_export_weldinfo', raise_exception=True)
def weldinfo_export_pdf(request):
    """
    Enhanced PDF export for Weld Information with professional formatting
    """
    import csv
    import io
    import logging
    from django.conf import settings
    from crms.models import Crinfo
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import landscape, A4, letter
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch, cm, mm
    from reportlab.pdfgen import canvas
    from reportlab.platypus.tableofcontents import TableOfContents
    from datetime import datetime
    import os
    
    # Initialize current_time at the beginning
    current_time = datetime.now()

    logger = logging.getLogger(__name__)

    # Helper functions for safe data handling
    def safe_int_conversion(value):
        """Helper function to safely convert value to int"""
        if value is None:
            return None
        if isinstance(value, str) and value.strip():
            try:
                return int(value.strip())
            except (ValueError, TypeError):
                return None
        if isinstance(value, (int, float)):
            try:
                return int(value)
            except (ValueError, TypeError):
                return None
        return None

    def safe_getattr(obj, attr, default=''):
        """Helper function to safely get attribute with default"""
        if obj is None:
            return default
        value = getattr(obj, attr, None)
        return value if value is not None else default

    try:
        # Get filter parameters with safe defaults
        selected_ids = request.GET.get('selected_ids', '')
        project_id = request.GET.get('project_id', '')
        contractor_id = request.GET.get('contractor_id', '')
        search_dwgno = request.GET.get('search_dwgno', '').strip()
        search_jointno = request.GET.get('search_jointno', '').strip()
        search_weld_sts = request.GET.get('search_weld_sts', '')
        search_welding_date_from = request.GET.get('search_welding_date_from', '').strip()
        search_welding_date_to = request.GET.get('search_welding_date_to', '').strip()
        
        # Debug logging
        logger.info(f"Filter parameters - project_id: {project_id}, contractor_id: {contractor_id}, selected_ids: {selected_ids}")
        
        if selected_ids and selected_ids.strip():
            # Handle selected specific records
            try:
                selected_ids_list = []
                for i in selected_ids.split(','):
                    if i.strip() and i.strip().isdigit():
                        selected_ids_list.append(int(i.strip()))
                if selected_ids_list:
                    queryset = WeldInfo.objects.filter(id__in=selected_ids_list)
                else:
                    queryset = WeldInfo.objects.none()
            except (ValueError, TypeError, AttributeError):
                logger.warning("Invalid selected_ids format")
                queryset = WeldInfo.objects.none()
        else:
            # Apply filters based on user permissions
            if request.user.is_superuser or request.user.is_staff:
                queryset = WeldInfo.objects.all()
            else:
                # Filter by user's allowed projects
                user_projects = Pjinfo.objects.filter(allowed_users=request.user, status='approved')
                user_contractors = Crinfo.objects.filter(allowed_users=request.user)
                queryset = WeldInfo.objects.filter(
                    dwgno__pjno__in=user_projects,
                    dwgno__ctr__in=user_contractors
                )
            
            # Apply additional filters with safe conversion
            project_id_int = safe_int_conversion(project_id)
            if project_id_int is not None:
                try:
                    queryset = queryset.filter(dwgno__pjno=project_id_int)
                except Exception as e:
                    logger.warning(f"Error filtering by project_id: {e}")
                    
            contractor_id_int = safe_int_conversion(contractor_id)
            if contractor_id_int is not None:
                try:
                    queryset = queryset.filter(dwgno__ctr=contractor_id_int)
                except Exception as e:
                    logger.warning(f"Error filtering by contractor_id: {e}")
                    
            if search_dwgno:
                queryset = queryset.filter(dwgno__dwgno__icontains=search_dwgno)
            if search_jointno:
                queryset = queryset.filter(jointno__jointno__icontains=search_jointno)
            if search_weld_sts:
                queryset = queryset.filter(weld_sts=search_weld_sts)
                
            # Filter by welding date range
            if search_welding_date_from:
                try:
                    date_from = datetime.strptime(search_welding_date_from, '%Y-%m-%d').date()
                    queryset = queryset.filter(welding_date__gte=date_from)
                except ValueError:
                    logger.warning("Invalid date format for search_welding_date_from")
                    pass  # Invalid date format, ignore filter
                    
            if search_welding_date_to:
                try:
                    date_to = datetime.strptime(search_welding_date_to, '%Y-%m-%d').date()
                    queryset = queryset.filter(welding_date__lte=date_to)
                except ValueError:
                    logger.warning("Invalid date format for search_welding_date_to")
                    pass  # Invalid date format, ignore filter

        # Optimize database queries
        queryset = queryset.select_related(
            'dwgno', 'dwgno__pjno', 'dwgno__ctr', 
            'spoolno', 'jointno', 'welder_no1', 'welder_no2', 'welder_no3', 'welder_no4',
            'approved_by', 'rejected_by'
        ).order_by('dwgno__dwgno', 'spoolno__spoolno', 'jointno__jointno')

        total_records = queryset.count()
        
        # Handle empty queryset
        if total_records == 0:
            response = HttpResponse(content_type='application/pdf')
            response['Content-Disposition'] = 'attachment; filename="weldinfo_empty_report.pdf"'
            
            doc = SimpleDocTemplate(response, pagesize=landscape(A4))
            elements = []
            styles = getSampleStyleSheet()
            
            # Add empty result message
            empty_msg = Paragraph("No welding information found matching your criteria.", styles['Heading2'])
            elements.append(empty_msg)
            
            doc.build(elements)
            return response

        # Create PDF response
        response = HttpResponse(content_type='application/pdf')
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"weldinfo_report_{timestamp}.pdf"
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        
        # Create PDF document with custom page size and margins
        doc = SimpleDocTemplate(
            response, 
            pagesize=landscape(A4),
            rightMargin=0.5*inch,
            leftMargin=0.5*inch,
            topMargin=1*cm,
            bottomMargin=0.6*inch
        )
        
        elements = []
        
        # Define custom styles
        styles = getSampleStyleSheet()
        
        # Title style
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            textColor=colors.darkblue,
            spaceAfter=5,
            alignment=1,  # Center alignment
            fontName='Helvetica-Bold'
        )
        
        # โหลดโลโก้
        logo_path = os.path.join(settings.BASE_DIR, 'static', 'images', 'oneteam.png')
        
        # Debug: แสดง path ที่กำลังหา
        logger.info(f"Looking for logo at: {logo_path}")
        logger.info(f"Logo file exists: {os.path.exists(logo_path)}")
        
        # สร้าง header พร้อมโลโก้ด้านหน้า title
        try:
            logger.info("Creating header with logo beside title for DAILY WELD REPORT")
            
            # สร้าง header แบบมีโลโก้ด้านหน้า title ในแถวเดียวกัน ใกล้กันมากขึ้น
            if os.path.exists(logo_path):
                from reportlab.platypus import Image
                logo_img = Image(logo_path, width=0.8*inch, height=0.4*inch)  # ขนาดเล็กลง
                header_table_data = [
                    [logo_img, Paragraph("DAILY WELD REPORT", title_style)]  # Logo และ Title ในแถวเดียวกัน
                ]
                header_colwidths = [30, 720]  # Adjusted for landscape: logo 30pt, title 720pt
                logger.info("Header created successfully with logo beside title")
            else:
                # ถ้าไม่มีโลโก้ ใส่แค่ title
                header_table_data = [[Paragraph("DAILY WELDING REPORT", title_style)]]
                header_colwidths = [750]  # Adjusted width for landscape
                logger.info("Logo not found, creating header with title only")
            
        except Exception as e:
            logger.error(f"Header creation failed: {str(e)}")
            # ถ้าเกิดข้อผิดพลาด ใส่แค่ title
            header_table_data = [[Paragraph("DAILY WELD REPORT", title_style)]]
            header_colwidths = [750]  # Adjusted width for landscape
            logger.info("Creating fallback header without logo")
        
        header_table = Table(header_table_data, colWidths=header_colwidths)
        
        # ตั้งค่า TableStyle สำหรับ header พร้อมโลโก้ด้านข้าง title - ปรับให้อยู่ตรงกลางมากขึ้น
        if len(header_table_data[0]) == 2:  # มีโลโก้ด้านข้าง title
            header_table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (0, 0), 'CENTER'),   # Logo กลาง
                ('ALIGN', (1, 0), (1, 0), 'CENTER'),   # Title กลางด้วย
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'), # ทั้งคู่อยู่ระดับเดียวกัน
                ('TOPPADDING', (0, 0), (-1, -1), 20),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 20),
                ('LEFTPADDING', (0, 0), (-1, -1), 50),  # เพิ่ม padding ซ้าย เพื่อดันให้เข้ากลางมากขึ้น
                ('RIGHTPADDING', (0, 0), (-1, -1), 50), # เพิ่ม padding ขวา เพื่อให้สมดุล
            ]))
        else:  # ไม่มีโลโก้
            header_table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (0, 0), 'CENTER'),   # Title กลาง
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('TOPPADDING', (0, 0), (-1, -1), 20),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 20),
            ]))

        elements.append(header_table)
        elements.append(Spacer(1, 10))
        
        # Create project information header table
        # Get project and contractor information from the first record
        first_obj = queryset.first() if queryset.exists() else None
        if first_obj:
            project_obj = first_obj.dwgno.pjno if first_obj.dwgno else None
            contractor_obj = first_obj.dwgno.ctr if first_obj.dwgno else None
        else:
            project_obj = None
            contractor_obj = None
        
        # Create header information table
        header_table_data = []
        
        # Get data from project and contractor objects with safe defaults
        client_name = safe_getattr(project_obj, 'client', 'PTT Global Chemical Public Company Limited')
        contractor_name = safe_getattr(contractor_obj, 'sub_con_name', 'GC Maintenance and Engineering Co., Ltd.')
        project_name = safe_getattr(project_obj, 'pjname', 'EGF Utilization & Integration With Olefins Plant GC2 (OLE4 ORP) Project')
        project_no = safe_getattr(project_obj, 'pjno', 'SH-20-22009-01')
        
        # Get weld location information from JointInfo table
        weld_location = 'ACE Shop'  # Default value
        if first_obj and hasattr(first_obj, 'jointno') and first_obj.jointno:
            joint_weld_location = safe_getattr(first_obj.jointno, 'weld_location', None)
            if joint_weld_location and joint_weld_location != '----------':
                weld_location = joint_weld_location
        
        # Create paragraph style for wrapping text
        wrap_style = ParagraphStyle(
            'WrapStyle',
            parent=styles['Normal'],
            fontSize=9,
            textColor=colors.black,
            alignment=0,  # Left alignment
            leftIndent=0,
            rightIndent=0,
        )
        
        # Create 4-column table structure with Paragraph objects for text wrapping
        # Row 1: Client and Contractor
        header_table_data.append([
            'Client:', Paragraph(client_name, wrap_style),
            'Contractor:', Paragraph(contractor_name, wrap_style)
        ])
        
        # Row 2: Project Name and Weld Location  
        header_table_data.append([
            'Project Name:', Paragraph(project_name, wrap_style),
            'Weld Location:', Paragraph(weld_location, wrap_style)
        ])
        
        # Row 3: Project No. and Report Date
        header_table_data.append([
            'Project No.:', Paragraph(project_no, wrap_style),
            'Report Date:', Paragraph(current_time.strftime('%d/%m/%Y'), wrap_style)
        ])
        
        # Create the header table with 4 columns - flexible widths based on content for landscape
        header_table = Table(header_table_data, colWidths=[3.55*cm, 11*cm, 3.55*cm, 11*cm])
        header_table.setStyle(TableStyle([
            # Grid and borders
            ('ALIGN', (0, 0), (0, -1), 'LEFT'),  # First column left align
            ('ALIGN', (1, 0), (1, -1), 'LEFT'),  # Second column left align
            ('ALIGN', (2, 0), (2, -1), 'LEFT'),  # Third column left align
            ('ALIGN', (3, 0), (3, -1), 'LEFT'),  # Fourth column left align
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),  # All cells top align
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
            ('RIGHTPADDING', (0, 0), (-1, -1), 8),
            # Background colors
            ('BACKGROUND', (0, 0), (-1, -1), colors.Color(0.95, 0.95, 0.95)),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('LINEWIDTH', (0, 0), (-1, -1), 1),
            # Font styling for labels
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),  # First column bold
            ('FONTNAME', (2, 0), (2, -1), 'Helvetica-Bold'),  # Third column bold
            ('FONTSIZE', (0, 0), (0, -1), 9),  # First column size
            ('FONTSIZE', (2, 0), (2, -1), 9),  # Third column size
        ]))
        
        elements.append(header_table)
        elements.append(Spacer(1, 5))
        
        # Prepare table data
        data = []
        
        # Create header style for text wrapping
        header_wrap_style = ParagraphStyle(
            'HeaderWrapStyle',
            parent=styles['Normal'],
            fontSize=8,
            textColor=colors.whitesmoke,
            alignment=1,  # Center alignment
            fontName='Helvetica-Bold',
            leftIndent=0,
            rightIndent=0,
        )
        
        # Create table headers for compact layout with multiple values per cell
        headers = [
            Paragraph('No.', header_wrap_style), 
            Paragraph('Drawing No.', header_wrap_style), 
            Paragraph('Sht No.', header_wrap_style),
            Paragraph('Rev No.', header_wrap_style),
            Paragraph('Spool No.', header_wrap_style),
            Paragraph('Joint No.', header_wrap_style),
            Paragraph('Weld Location', header_wrap_style),
            Paragraph('Joint Type', header_wrap_style),
            Paragraph('Size', header_wrap_style),
            Paragraph('WPS No.', header_wrap_style),
            Paragraph('welder no', header_wrap_style),
            Paragraph('Deg', header_wrap_style),
            Paragraph('Weld Date', header_wrap_style),
            Paragraph('VT Date', header_wrap_style),
            Paragraph('Status', header_wrap_style),
        ]
        data.append(headers)
        
        # Create data row style for text wrapping with line spacing
        data_wrap_style = ParagraphStyle(
            'DataWrapStyle',
            parent=styles['Normal'],
            fontSize=8,
            textColor=colors.black,
            alignment=1,  # Center alignment
            leftIndent=0,
            rightIndent=0,
            leading=12,  # Add line spacing for better separation
        )
        
        # Data rows with enhanced formatting
        row_number = 1
        for obj in queryset:
            # Get drawing information safely
            dwg = obj.dwgno
            dwgno = safe_getattr(dwg, 'dwgno', '')
            shtno = safe_getattr(dwg, 'shtno', '')
            revno = safe_getattr(dwg, 'revno', '')
            spoolno = safe_getattr(obj.spoolno, 'spoolno', '') if obj.spoolno else ''
            jointno = safe_getattr(obj.jointno, 'jointno', '') if obj.jointno else ''
            
            # Get joint information safely (from JointInfo model)
            joint = obj.jointno
            weld_location = safe_getattr(joint, 'weld_location', '') if joint else ''
            jointtype = safe_getattr(joint, 'jointtype', '') if joint and joint.jointtype else ''
            size = safe_getattr(joint, 'size', None) if joint else None
            wps_no = safe_getattr(joint, 'wps_no', '') if joint else ''
            
            # Get welder information - combine all welders in one cell
            welder_list = []
            deg_list = []
            
            if obj.welder_no1:
                welder_no = safe_getattr(obj.welder_no1, 'welderno', '')
                if welder_no:
                    welder_list.append(str(welder_no))
            if obj.deg_of_weld1:
                deg_list.append(str(obj.deg_of_weld1))
            
            if obj.welder_no2:
                welder_no = safe_getattr(obj.welder_no2, 'welderno', '')
                if welder_no:
                    welder_list.append(str(welder_no))
            if obj.deg_of_weld2:
                deg_list.append(str(obj.deg_of_weld2))
                
            if obj.welder_no3:
                welder_no = safe_getattr(obj.welder_no3, 'welderno', '')
                if welder_no:
                    welder_list.append(str(welder_no))
            if obj.deg_of_weld3:
                deg_list.append(str(obj.deg_of_weld3))
                
            if obj.welder_no4:
                welder_no = safe_getattr(obj.welder_no4, 'welderno', '')
                if welder_no:
                    welder_list.append(str(welder_no))
            if obj.deg_of_weld4:
                deg_list.append(str(obj.deg_of_weld4))
            
            # Create multi-line content for welder and degree columns with line separators
            welder_content = '<br/>'.join(welder_list) if welder_list else ''
            deg_content = '<br/>'.join(deg_list) if deg_list else ''
            
            # Format dates without zero padding
            weld_date = ''
            if obj.welding_date:
                try:
                    weld_date = f"{obj.welding_date.day}/{obj.welding_date.month}/{obj.welding_date.strftime('%y')}"
                except Exception:
                    weld_date = str(obj.welding_date) if obj.welding_date else ''
                    
            vt_date = ''
            if obj.welding_VTdate:
                try:
                    vt_date = f"{obj.welding_VTdate.day}/{obj.welding_VTdate.month}/{obj.welding_VTdate.strftime('%y')}"
                except Exception:
                    vt_date = str(obj.welding_VTdate) if obj.welding_VTdate else ''
            
            # Status formatting
            status = safe_getattr(obj, 'weld_sts', '')
            
            # Format joint type and size for display - handle None values safely
            jointtype_display = str(jointtype) if jointtype else ''
            
            # Safe size formatting with proper error handling
            size_display = ''
            if size is not None:
                try:
                    if isinstance(size, (int, float)):
                        size_float = float(size)
                        size_display = f"{size_float:.3f}".rstrip('0').rstrip('.')
                    elif isinstance(size, str) and size.strip():
                        size_float = float(size)
                        size_display = f"{size_float:.3f}".rstrip('0').rstrip('.')
                    else:
                        size_display = str(size) if size else ''
                except (ValueError, TypeError):
                    size_display = str(size) if size else ''
            
            row = [
                Paragraph(str(row_number), data_wrap_style),
                Paragraph(dwgno, data_wrap_style),
                Paragraph(shtno, data_wrap_style),
                Paragraph(revno, data_wrap_style),
                Paragraph(spoolno, data_wrap_style),
                Paragraph(jointno, data_wrap_style),
                Paragraph(weld_location, data_wrap_style),
                Paragraph(jointtype_display, data_wrap_style),
                Paragraph(size_display, data_wrap_style),
                Paragraph(wps_no, data_wrap_style),
                Paragraph(welder_content, data_wrap_style),
                Paragraph(deg_content, data_wrap_style),
                Paragraph(weld_date, data_wrap_style),
                Paragraph(vt_date, data_wrap_style),
                Paragraph(status, data_wrap_style),
            ]
            data.append(row)
            row_number += 1
        
        # Column widths for expanded layout with additional drawing information
        col_widths = [0.8*cm, 5*cm, 1.2*cm, 1.2*cm, 1.3*cm, 1.2*cm, 2*cm, 1.5*cm, 1.5*cm, 3.1*cm, 2.5*cm, 1.8*cm, 2*cm, 2*cm, 2*cm]
        
        table = Table(data, colWidths=col_widths, repeatRows=1)
        
        # Standard table styling for compact layout
        table_style = TableStyle([
            # Header row styling
            ('BACKGROUND', (0, 0), (-1, 0), colors.Color(0.2, 0.4, 0.6)),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 8),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('TOPPADDING', (0, 0), (-1, 0), 8),
            
            # Data rows styling
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.Color(0.95, 0.95, 0.95), colors.white]),
            ('TOPPADDING', (0, 1), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 4),
            
            # Grid and borders
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('LINEBELOW', (0, 0), (-1, 0), 2, colors.Color(0.2, 0.4, 0.6)),
        ])
        
        # Apply conditional row formatting based on approval status
        for i, obj in enumerate(list(queryset), 1):  # Start from 1 to skip header
            if hasattr(obj, 'weld_sts') and obj.weld_sts == 'approved':
                table_style.add('BACKGROUND', (0, i), (-1, i), colors.Color(0.9, 1.0, 0.9))  # Light green
            elif hasattr(obj, 'weld_sts') and obj.weld_sts == 'rejected':
                table_style.add('BACKGROUND', (0, i), (-1, i), colors.Color(1.0, 0.9, 0.9))  # Light red
        
        table.setStyle(table_style)
        elements.append(table)
        
        # Add signature table footer with 3mm spacing
        elements.append(Spacer(1, 3*mm))  # 3 มิลลิเมตรระยะห่าง
        
        # Create signature header style for smaller text
        signature_header_style = ParagraphStyle(
            'SignatureHeaderStyle',
            parent=styles['Normal'],
            fontSize=8,
            textColor=colors.black,
            alignment=1,  # Center alignment
            fontName='Helvetica-Bold',
            leftIndent=0,
            rightIndent=0,
        )
        
        # Create signature label style for smaller text
        signature_label_style = ParagraphStyle(
            'SignatureLabelStyle',
            parent=styles['Normal'],
            fontSize=8,
            textColor=colors.black,
            alignment=0,  # Left alignment
            fontName='Helvetica-Bold',
            leftIndent=0,
            rightIndent=0,
        )
        
        # Create center wrap style for company names
        center_wrap_style = ParagraphStyle(
            'CenterWrapStyle',
            parent=styles['Normal'],
            fontSize=9,
            textColor=colors.black,
            alignment=1,  # Center alignment
            leftIndent=0,
            rightIndent=0,
        )
        
        # Create signature table data
        signature_table_data = [
            ['', 
             Paragraph('INSPECTED BY', signature_header_style), 
             Paragraph('REVIEWED / APPROVED BY', signature_header_style), 
             Paragraph('WITNESSED / APPROVED BY', signature_header_style)],
            [Paragraph('COMPANY', signature_label_style), Paragraph(contractor_name, center_wrap_style), '', Paragraph(client_name, center_wrap_style)],
            [Paragraph('SIGNATURE', signature_label_style), '', '', ''],
            [Paragraph('NAME', signature_label_style), '', '', ''],
            [Paragraph('DATE', signature_label_style), '', '', '']
        ]
        
        # Create signature table with appropriate column widths for landscape
        signature_col_widths = [5.2*cm, 8*cm, 8*cm, 8*cm]  # Adjust widths for landscape
        signature_table = Table(signature_table_data, colWidths=signature_col_widths)
        
        # Style the signature table
        signature_table_style = TableStyle([
            # Header row styling
            ('BACKGROUND', (1, 0), (-1, 0), colors.white),
            ('TEXTCOLOR', (1, 0), (-1, 0), colors.black),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            
            # First column (labels) styling - white background
            ('BACKGROUND', (0, 1), (0, -1), colors.white),
            ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
            ('ALIGN', (0, 1), (0, -1), 'LEFT'),
            
            # All data cells white background
            ('BACKGROUND', (1, 1), (-1, -1), colors.white),
            
            # Cell padding
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('LEFTPADDING', (0, 0), (-1, -1), 6),
            ('RIGHTPADDING', (0, 0), (-1, -1), 6),
            
            # Grid and borders
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('LINEWIDTH', (0, 0), (-1, -1), 1),
        ])
        
        signature_table.setStyle(signature_table_style)
        elements.append(signature_table)
        
        # Build PDF
        doc.build(elements)
        
        logger.info(f"PDF export completed successfully for user {request.user.username}, {total_records} records")
        return response
        
    except Exception as e:
        logger.error(f"Error in weldinfo_export_pdf: {str(e)}")
        # Return error response
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="weldinfo_error.pdf"'
        
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=landscape(A4))
        elements = []
        styles = getSampleStyleSheet()
        
        error_msg = Paragraph(f"Error generating PDF report: {str(e)}", styles['Heading2'])
        elements.append(error_msg)
        
        doc.build(elements)
        pdf = buffer.getvalue()
        buffer.close()
        response.write(pdf)
        return response


#=======================================================================================================



from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, permission_required
from django.core.paginator import Paginator
from .models import Ndtinfo, WeldInfo, Pjinfo
from .forms import NdtinfoForm
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.utils import timezone
import csv

@login_required
@permission_required('ppms.can_view_ndtinfo', raise_exception=True)
def ndtinfo_list(request):
    from crms.models import Crinfo  # Import here to avoid circular import

    # Filter projects and contractors by user permission
    if request.user.is_superuser or request.user.is_staff:
        projects = Pjinfo.objects.filter(status='approved')
        contractors = Crinfo.objects.all()
        ndtinfos = Ndtinfo.objects.all().select_related('dwgno', 'dwgno__ctr', 'dwgno__pjno', 'spoolno', 'jointno')
    else:
        projects = Pjinfo.objects.filter(status='approved', allowed_users=request.user)
        contractors = Crinfo.objects.filter(allowed_users=request.user)
        ndtinfos = Ndtinfo.objects.filter(
            dwgno__pjno__in=projects,
            dwgno__ctr__in=contractors
        ).select_related('dwgno', 'dwgno__ctr', 'dwgno__pjno', 'spoolno', 'jointno')

    project_id = request.GET.get('project_id')
    contractor_id = request.GET.get('contractor_id')
    search_dwgno = request.GET.get('search_dwgno', '').strip()
    search_jointno = request.GET.get('search_jointno', '').strip()
    search_ndtno = request.GET.get('search_ndtno', '').strip()

    selected_project = None
    selected_contractor = None

    if project_id:
        if request.user.is_superuser or request.user.is_staff:
            selected_project = get_object_or_404(Pjinfo, id=project_id, status='approved')
        else:
            selected_project = get_object_or_404(Pjinfo, id=project_id, status='approved', allowed_users=request.user)
        ndtinfos = ndtinfos.filter(dwgno__pjno=selected_project)

    if contractor_id:
        if request.user.is_superuser or request.user.is_staff:
            selected_contractor = get_object_or_404(Crinfo, id=contractor_id)
        else:
            selected_contractor = get_object_or_404(Crinfo, id=contractor_id, allowed_users=request.user)
        ndtinfos = ndtinfos.filter(dwgno__ctr=selected_contractor)

    if search_dwgno:
        ndtinfos = ndtinfos.filter(dwgno__dwgno__icontains=search_dwgno)
    if search_jointno:
        ndtinfos = ndtinfos.filter(jointno__jointno__icontains=search_jointno)
    if search_ndtno:
        ndtinfos = ndtinfos.filter(ndt_no__icontains=search_ndtno)

    paginator = Paginator(ndtinfos, 8)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'projects': projects,
        'contractors': contractors,
        'page_obj': page_obj,
        'selected_project': selected_project,
        'selected_contractor': selected_contractor,
        'search_dwgno': search_dwgno,
        'search_jointno': search_jointno,
        'search_ndtno': search_ndtno,
        'show_contractor': True,  # For template to display contractor info after project
    }
    return render(request, 'ppms/ndtinfo_list.html', context)

@login_required
@permission_required('ppms.can_add_ndtinfo', raise_exception=True)
def ndtinfo_create(request):
    weldinfo_id = request.GET.get('weldinfo_id')
    
    if weldinfo_id:
        weldinfo = get_object_or_404(WeldInfo, id=weldinfo_id)
        # ตรวจสอบสิทธิ์การเข้าถึงโปรเจค
        if not request.user.is_superuser and not weldinfo.dwgno.pjno.allowed_users.filter(id=request.user.id).exists():
            raise PermissionDenied
    
    if request.method == 'POST':
        form = NdtinfoForm(request.POST)
        if form.is_valid():
            ndtinfo = form.save(commit=False)
            ndtinfo.created_by = request.user  # ตั้งค่าผู้สร้างเป็นผู้ใช้งานที่ล็อกอิน
            ndtinfo.created_at = timezone.now()  # ตั้งค่าวันที่สร้างเป็นปัจจุบัน
            ndtinfo.user = request.user  # ตั้งค่าผู้สร้างเป็นผู้ใช้งานที่ล็อกอิน
            # เชื่อมโยง NDT กับ WeldInfo
            if weldinfo:
                ndtinfo.weldinfo = weldinfo
            # ตรวจสอบสิทธิ์อีกครั้งก่อนบันทึก
            if not request.user.is_superuser and not ndtinfo.dwgno.pjno.allowed_users.filter(id=request.user.id).exists():
                raise PermissionDenied
            ndtinfo.save()
            messages.success(request, 'NDT information created successfully.')
            return redirect('ndtinfo_list')  # กลับไปที่ weldinfo_list หลังจากสร้างสำเร็จ
    else:
        initial_data = {}
        if weldinfo_id:
            weldinfo = get_object_or_404(WeldInfo, id=weldinfo_id)
            initial_data = {
                'dwgno': weldinfo.dwgno.id,
                'spoolno': weldinfo.spoolno.id,
                'jointno': weldinfo.jointno.id,
                'welder_no1': weldinfo.welder_no1.id if weldinfo.welder_no1 else None,
                'deg_of_weld1': weldinfo.deg_of_weld1,
                'welder_no2': weldinfo.welder_no2.id if weldinfo.welder_no2 else None,
                'deg_of_weld2': weldinfo.deg_of_weld2,
                'welder_no3': weldinfo.welder_no3.id if weldinfo.welder_no3 else None,
                'deg_of_weld3': weldinfo.deg_of_weld3,
                'welder_no4': weldinfo.welder_no4.id if weldinfo.welder_no4 else None,
                'deg_of_weld4': weldinfo.deg_of_weld4,
            }
        form = NdtinfoForm(initial=initial_data)
    
    return render(request, 'ppms/ndtinfo_form.html', {'form': form})

@login_required
@permission_required('ppms.can_edit_ndtinfo', raise_exception=True)
def ndtinfo_update(request, pk):
    ndtinfo = get_object_or_404(Ndtinfo, pk=pk)
    # ตรวจสอบสิทธิ์การเข้าถึง
    if not request.user.is_superuser and not ndtinfo.dwgno.pjno.allowed_users.filter(id=request.user.id).exists():
        raise PermissionDenied
    
    if request.method == 'POST':
        form = NdtinfoForm(request.POST, instance=ndtinfo)
        if form.is_valid():
            ndtinfo = form.save(commit=False)
            ndtinfo.updated_by = request.user  # ตั้งค่าผู้แก้ไขเป็นผู้ใช้งานที่ล็อกอิน
            ndtinfo.updated_at = timezone.now()  # ตั้งค่าวันที่แก้ไขเป็นปัจจุบัน
            ndtinfo.save()
            messages.success(request, 'NDT information updated successfully.')
            return redirect('ndtinfo_list')
    else:
        form = NdtinfoForm(instance=ndtinfo)
    return render(request, 'ppms/ndtinfo_form.html', {'form': form})

@login_required
@permission_required('ppms.can_delete_ndtinfo', raise_exception=True)
def ndtinfo_delete(request, pk):
    ndtinfo = get_object_or_404(Ndtinfo, pk=pk)
    # ตรวจสอบสิทธิ์การเข้าถึง
    if not request.user.is_superuser and not ndtinfo.dwgno.pjno.allowed_users.filter(id=request.user.id).exists():
        raise PermissionDenied
    
    if request.method == 'POST':
        ndtinfo.delete()
        messages.success(request, 'NDT information deleted successfully.')
        return redirect('ndtinfo_list')
    return render(request, 'ppms/ndtinfo_confirm_delete.html', {'ndtinfo': ndtinfo})


#== Export NDT information to PDF
from django.http import HttpResponse
from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Image, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from django.contrib.auth.decorators import login_required, permission_required
import io
from datetime import datetime
import os
from django.conf import settings
from reportlab.platypus import Image

@login_required
@permission_required('ppms.can_view_ndtinfo', raise_exception=True)
def ndtinfo_export_pdf(request):
    selected_ndts = request.GET.getlist('selected_ndts')
    project_id = request.GET.get('project_id')

    # Filter queryset based on selection and permissions
    if selected_ndts:
        ndtinfos = Ndtinfo.objects.filter(id__in=selected_ndts)
    else:
        if request.user.is_superuser:
            ndtinfos = Ndtinfo.objects.all()
        else:
            ndtinfos = Ndtinfo.objects.filter(dwgno__pjno__allowed_users=request.user)
        if project_id:
            ndtinfos = ndtinfos.filter(dwgno__pjno_id=project_id)
    
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        rightMargin=30,
        leftMargin=40,  # ปรับขอบซ้ายให้ NDT No ชิดขอบมากขึ้น
        topMargin=30,
        bottomMargin=30
    )
    elements = []
    styles = getSampleStyleSheet()

    # ===== โหลดโลโก้ (ปรับ path ให้ถูกต้อง) =====
    logo_left_path = os.path.join(settings.BASE_DIR, 'static', 'images', 'oneteam.png')
    logo_right_path = os.path.join(settings.BASE_DIR, 'static', 'images', 'oneteamwhite.png')

    logo_left = Image(logo_left_path, width=75, height=33)
    logo_right = Image(logo_right_path, width=80, height=40)

    header_table = Table([
        [logo_left, Paragraph("NDT REQUEST", styles['Title']), logo_right]
    ], colWidths=[100, 580, 100])
    header_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (0, 0), 'LEFT'),
        ('ALIGN', (1, 0), (1, 0), 'CENTER'),
        ('ALIGN', (2, 0), (2, 0), 'RIGHT'), 
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    elements.append(header_table)

    # ===== ดึงข้อมูลโปรเจค/ลูกค้า/ผู้รับเหมา/วันที่ =====
    if ndtinfos.exists():
        ndtinfo_first = ndtinfos.first()
        pj = ndtinfos.first().dwgno.pjno
        project_name = getattr(pj, 'pjname', '-')
        project_no = getattr(pj, 'pjno', '-')
        client_name = getattr(pj, 'client', '-')
        ph_detail = getattr(ndtinfo_first, 'ph_detail', '-') or '-'
        ph_ndt_sts = getattr(ndtinfo_first, 'ph_ndt_sts', '-') or '-'
        ndt_result = getattr(ndtinfo_first, 'ndt_result', '-') or '-'
        create_by = getattr(ndtinfo_first, 'created_by', None)
        if create_by:
            create_by_name = create_by.get_full_name() or create_by.username

        weldinfo_first = WeldInfo.objects.filter(dwgno=ndtinfos.first().dwgno).first()
        if (
            weldinfo_first and
            weldinfo_first.welder_no1 and
            hasattr(weldinfo_first.welder_no1, 'crid') and
            weldinfo_first.welder_no1.crid and
            hasattr(weldinfo_first.welder_no1.crid, 'sub_con_no')
        ):
            contractor_id = getattr(weldinfo_first.welder_no1.crid, 'sub_con_no', '-')
        else:
            contractor_id = '-'
    else:
        project_name = "-"
        project_no = "-"
        client_name = "-"
        contractor_id = "-"
        ph_detail = "-"
        ph_ndt_sts = "-"
        ndt_result = "-"
        create_by = None

    today_str = datetime.now().strftime('%d-%m-%Y')

    project_info_data = [
        [
            Paragraph(f"<b>Project Name:</b> {project_name}", styles['Normal']),
            Paragraph(f"<b>PWHT/PREH Details:</b> {ph_detail}", styles['Normal']),
            Paragraph(f"<b>NDT Request Status:</b> {ndt_result}", styles['Normal']),
        ],
        [
            Paragraph(f"<b>Client Name:</b> {client_name}", styles['Normal']),
            Paragraph(f"<b>NDT Request Status:</b> {ph_ndt_sts}", styles['Normal']),
            Paragraph(f"<b>Created By:</b> {create_by_name if create_by else '-'}", styles['Normal']),
        ],
        [
            Paragraph(f"<b>Project No:</b> {project_no}", styles['Normal']),
            Paragraph(f"<b>Contractor ID:</b> {contractor_id}", styles['Normal']),
            Paragraph(f"<b>Date:</b> {today_str}", styles['Normal']),
        ]
    ]
    project_info_table = Table(project_info_data, colWidths=[320, 260, 180])
    project_info_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.black),
        ('INNERGRID', (0, 0), (-1, -1), 0.25, colors.black),
    ]))
    elements.append(project_info_table)
    elements.append(Paragraph("<br/>", styles['Normal']))

    wrap_style = ParagraphStyle(
        name='Wrap',
        fontName='Helvetica',
        fontSize=8,
        leading=10,
        wordWrap='CJK',
    )
    col_widths = [50, 130, 30, 25, 35, 25, 25, 25, 30, 30, 60, 40, 50, 40, 35, 40, 40, 50]
    data = [[
        Paragraph('NDT No', wrap_style),
        Paragraph('Drawing No', wrap_style),
        Paragraph('Spool No', wrap_style),
        Paragraph('Joint No', wrap_style),
        Paragraph('Sht No', wrap_style),
        Paragraph('Rev No', wrap_style),
        Paragraph('Size', wrap_style),
        Paragraph('Sch', wrap_style),
        Paragraph('WHK', wrap_style),
        Paragraph('Joint Type', wrap_style),
        Paragraph('Weld Process', wrap_style),
        Paragraph('Material', wrap_style),
        Paragraph('Welder No', wrap_style),
        Paragraph('Deg of Weld', wrap_style),
        Paragraph('Method', wrap_style),
        Paragraph('Joint Condit', wrap_style),
        Paragraph('WD.Req Status', wrap_style),
        Paragraph('Req Pur', wrap_style),
    ]]

    if ndtinfos.exists():
        for ndt in ndtinfos:
            joint = ndt.jointno
            size_val = joint.size
            try:
                size_val = float(size_val)
                if size_val == int(size_val):
                    size_str = str(int(size_val))
                else:
                    size_str = str(size_val).rstrip('0').rstrip('.')
            except Exception:
                size_str = str(size_val)
            data.append([
                Paragraph(str(ndt.ndt_no), wrap_style),
                Paragraph(str(ndt.dwgno.dwgno), wrap_style),
                Paragraph(str(ndt.spoolno.spoolno), wrap_style),
                Paragraph(str(ndt.jointno.jointno), wrap_style),
                Paragraph(str(ndt.dwgno.shtno), wrap_style),
                Paragraph(str(ndt.dwgno.revno), wrap_style),
                Paragraph(size_str, wrap_style),
                Paragraph(str(joint.sch), wrap_style),
                Paragraph(str(joint.wallthk), wrap_style),
                Paragraph(str(joint.jointtype), wrap_style),
                Paragraph(str(joint.weldprocess), wrap_style),
                Paragraph(str(joint.matsgrade), wrap_style),
                Paragraph("\n".join(filter(None, [
                    str(ndt.welder_no1.welder_no1) if ndt.welder_no1 else None,
                    str(ndt.welder_no2.welder_no2) if ndt.welder_no2 else None,
                    str(ndt.welder_no3.welder_no3) if ndt.welder_no3 else None,
                    str(ndt.welder_no4.welder_no4) if ndt.welder_no4 else None,
                ])), wrap_style),
                Paragraph("\n".join(filter(None, [
                    str(ndt.deg_of_weld1.deg_of_weld1) if ndt.deg_of_weld1 else None,
                    str(ndt.deg_of_weld2.deg_of_weld2) if ndt.deg_of_weld2 else None,
                    str(ndt.deg_of_weld3.deg_of_weld3) if ndt.deg_of_weld3 else None,
                    str(ndt.deg_of_weld4.deg_of_weld4) if ndt.deg_of_weld4 else None,
                ])), wrap_style),
                Paragraph(str(ndt.ndt_method), wrap_style),
                Paragraph(str(ndt.jnt_cond), wrap_style),
                Paragraph(str(ndt.wd_pur), wrap_style),
                Paragraph(str(ndt.ndt_addpurpose), wrap_style),
            ])
    else:
        data.append([Paragraph("No data selected.", wrap_style)] + [Paragraph("", wrap_style)] * (len(col_widths) - 1))

    main_table = Table(data, colWidths=col_widths, repeatRows=1)
    main_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.yellow),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('BACKGROUND', (0, 1), (-1, -1), colors.white),
        ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 4),
        ('RIGHTPADDING', (0, 0), (-1, -1), 4),
        ('TOPPADDING', (0, 0), (-1, -1), 2),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
    ]))
    elements.append(main_table)
    doc.build(elements)

    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    filename = f"ndtinfo_report_{datetime.now().strftime('%Y%m%d')}.pdf"
    response['Content-Disposition'] = f'attachment; filename={filename}'
    return response


@login_required
@permission_required('ppms.can_export_ndtinfo', raise_exception=True)
def ndtinfo_export_csv(request):
    queryset = Ndtinfo.objects.all()
    # ...เพิ่ม filter ตาม GET params ถ้ามี...

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="ndtinfo_list.csv"'
    writer = csv.writer(response)
    writer.writerow([
        'ID',
        'Project No', 'Contractor', 'Drawing Number', 'Area Unit', 'PID No', 'Line No', 'Line Class', 'Sheet No', 'Rev No',
        'Spool Number', 'Joint Number',
        'Welder 1', 'Degree of Weld 1',
        'Welder 2', 'Degree of Weld 2',
        'Welder 3', 'Degree of Weld 3',
        'Welder 4', 'Degree of Weld 4',
        'NDT No', 'Method', 'Welder Req Status', 'Result', 'NDT-Add-Pur', 'Date', 'Joint Condition', 'NDT Request'
    ])
    for obj in queryset:
        dwg = obj.dwgno
        writer.writerow([
            obj.id,
            getattr(dwg.pjno, 'pjno', '') if dwg and dwg.pjno else '',
            f"{getattr(dwg.ctr, 'sub_con_no', '')} - {getattr(dwg.ctr, 'sub_con_name', '')}" if dwg and dwg.ctr else '',
            getattr(dwg, 'dwgno', '') if dwg else '',
            getattr(dwg, 'areaUnit', '') if dwg else '',
            getattr(dwg, 'pidNo', '') if dwg else '',
            getattr(dwg, 'lineno', '') if dwg else '',
            getattr(dwg, 'lineclass', '') if dwg else '',
            getattr(dwg, 'shtno', '') if dwg else '',
            getattr(dwg, 'revno', '') if dwg else '',
            getattr(obj.spoolno, 'spoolno', ''),
            getattr(obj.jointno, 'jointno', ''),
            str(getattr(obj, 'welder_no1', '')) if getattr(obj, 'welder_no1', None) else '',
            getattr(obj, 'deg_of_weld1', ''),
            str(getattr(obj, 'welder_no2', '')) if getattr(obj, 'welder_no2', None) else '',
            getattr(obj, 'deg_of_weld2', ''),
            str(getattr(obj, 'welder_no3', '')) if getattr(obj, 'welder_no3', None) else '',
            getattr(obj, 'deg_of_weld3', ''),
            str(getattr(obj, 'welder_no4', '')) if getattr(obj, 'welder_no4', None) else '',
            getattr(obj, 'deg_of_weld4', ''),
            obj.ndt_no,
            obj.ndt_method,
            obj.wd_pur,
            obj.ndt_result,
            obj.ndt_addpurpose,
            obj.ndt_date,
            obj.jnt_cond,
            obj.ndt_rq_sts,
        ])
    return response
#=======================================================================================================
# สร้างรายงาน NDT report
 

from django.contrib.auth.decorators import login_required, permission_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import NdtRepinfo, Ndtinfo
from .forms import NdtRepinfoForm
from django.core.paginator import Paginator

@login_required
@permission_required('ppms.can_view_ndtreportinfo', raise_exception=True)
def ndtrepinfo_list(request):
    from crms.models import Crinfo  # Import here to avoid circular import

    # กรองโปรเจคและผู้รับเหมาที่ user มีสิทธิ์
    if request.user.is_superuser or request.user.is_staff:
        projects = Pjinfo.objects.filter(status='approved')
        contractors = Crinfo.objects.all()
        ndtrepinfos = NdtRepinfo.objects.all().select_related(
            'ndt_no',
            'ndt_no__dwgno',
            'ndt_no__dwgno__pjno',
            'ndt_no__dwgno__ctr',
            'ndt_no__jointno'
        ).order_by('-report_date')
    else:
        projects = Pjinfo.objects.filter(status='approved', allowed_users=request.user)
        contractors = Crinfo.objects.filter(allowed_users=request.user)
        ndtrepinfos = NdtRepinfo.objects.filter(
            ndt_no__dwgno__pjno__in=projects,
            ndt_no__dwgno__ctr__in=contractors
        ).select_related(
            'ndt_no',
            'ndt_no__dwgno',
            'ndt_no__dwgno__pjno',
            'ndt_no__dwgno__ctr',
            'ndt_no__jointno'
        ).order_by('-report_date')

    contractor_id = request.GET.get('contractor_id')
    search_report_no = request.GET.get('search_report_no', '')
    search_ndtno = request.GET.get('search_ndtno', '')
    search_dwgno = request.GET.get('search_dwgno', '')
    search_jointno = request.GET.get('search_jointno', '')

    selected_project = None
    selected_contractor = None

    if contractor_id:
        if request.user.is_superuser or request.user.is_staff:
            selected_contractor = get_object_or_404(Crinfo, id=contractor_id)
        else:
            selected_contractor = get_object_or_404(Crinfo, id=contractor_id, allowed_users=request.user)
        ndtrepinfos = ndtrepinfos.filter(ndt_no__dwgno__ctr=selected_contractor)

    # Apply additional filters
    if search_report_no:
        ndtrepinfos = ndtrepinfos.filter(report_no__icontains=search_report_no)
    if search_ndtno:
        ndtrepinfos = ndtrepinfos.filter(ndt_no__ndt_no__icontains=search_ndtno)
    if search_dwgno:
        ndtrepinfos = ndtrepinfos.filter(ndt_no__dwgno__dwgno__icontains=search_dwgno)
    if search_jointno:
        ndtrepinfos = ndtrepinfos.filter(ndt_no__jointno__jointno__icontains=search_jointno)

    # Pagination
    paginator = Paginator(ndtrepinfos, 8)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'ndtrepinfos': page_obj,
        'projects': projects,
        'contractors': contractors,
        'selected_project': selected_project,
        'selected_contractor': selected_contractor,
        'search_report_no': search_report_no,
        'search_ndtno': search_ndtno,
        'search_dwgno': search_dwgno,
        'search_jointno': search_jointno,
        'page_obj': page_obj,
        'show_contractor': True,
    }
    return render(request, 'ppms/ndtrepinfo_list.html', context)


@login_required
@permission_required('ppms.can_add_ndtreportinfo', raise_exception=True)
def ndtrepinfo_create(request):
    ndt_id = request.GET.get('ndt_id')
    initial_data = {}
    ndtrepinfo = None  # เพิ่มบรรทัดนี้
    
    if ndt_id:
        try:
            ndtinfo = Ndtinfo.objects.get(pk=ndt_id)
            initial_data = {
                'ndt_no': ndtinfo,
                'ndt_result': ndtinfo.ndt_result  # Now this will work with CharField
            }
        except Ndtinfo.DoesNotExist:
            messages.error(request, 'NDT information not found.')
            return redirect('ndtinfo_list')

    if request.method == 'POST':
        form = NdtRepinfoForm(request.POST, request.FILES)
        if form.is_valid():
            ndtrepinfo = form.save(commit=False)
            ndtrepinfo.report_by = request.user
            
            # Update the NDT info status
            ndtinfo = ndtrepinfo.ndt_no
            ndtinfo.ndt_result = form.cleaned_data['ndt_result']
            ndtinfo.save()
            
            ndtrepinfo.save()
            messages.success(request, 'NDT Report created and status updated successfully.')
            return redirect('ndtrepinfo_list')
    else:
        form = NdtRepinfoForm(initial=initial_data)
    
    return render(request, 'ppms/ndtrepinfo_form.html', {
        'form': form,
        'title': 'CREATE NDT REPORT', 'ndtrepinfo': ndtrepinfo
    })


@login_required
@permission_required('ppms.can_edit_ndtreportinfo', raise_exception=True)
def ndtrepinfo_update(request, pk):
    ndtrepinfo = get_object_or_404(NdtRepinfo, pk=pk)
    
    if not request.user.is_superuser and ndtrepinfo.report_by != request.user:
        messages.error(request, 'You do not have permission to edit this report.')
        return redirect('ndtrepinfo_list')
    
    if request.method == 'POST':
        form = NdtRepinfoForm(request.POST, request.FILES, instance=ndtrepinfo)
        if form.is_valid():
            form.save()
            messages.success(request, 'NDT Report updated successfully.')
            return redirect('ndtrepinfo_list')
    else:
        form = NdtRepinfoForm(instance=ndtrepinfo)
    
    return render(request, 'ppms/ndtrepinfo_form.html', {
        'form': form,
        'title': 'Update NDT Report'
    })

@login_required
@permission_required('ppms.can_delete_ndtreportinfo', raise_exception=True)
def ndtrepinfo_delete(request, pk):
    ndtrepinfo = get_object_or_404(NdtRepinfo, pk=pk)
    
    if not request.user.is_superuser and ndtrepinfo.report_by != request.user:
        messages.error(request, 'You do not have permission to delete this report.')
        return redirect('ndtrepinfo_list')
    
    if request.method == 'POST':
        ndtrepinfo.delete()
        messages.success(request, 'NDT Report deleted successfully.')
        return redirect('ndtrepinfo_list')
    
    return render(request, 'ppms/ndtrepinfo_confirm_delete.html', {
        'ndtrepinfo': ndtrepinfo
    })


from django.http import HttpResponse
import csv

@login_required
@permission_required('ppms.can_view_ndtreportinfo', raise_exception=True)
def ndtrepinfo_export_csv(request):
    import csv
    from .models import JointInfo, FitupInfo, WeldInfo, Ndtinfo, NdtRepinfo
    from crms.models import Crinfo
    from django.db.models import Q

    # รับ search parameters
    contractor_id = request.GET.get('contractor_id')
    search_dwgno = request.GET.get('search_dwgno', '').strip()
    search_jointno = request.GET.get('search_jointno', '').strip()
    search_ndtno = request.GET.get('search_ndtno', '').strip()
    search_report_no = request.GET.get('search_report_no', '').strip()

    # กำหนด base queryset สำหรับ projects และ contractors ตาม permission
    if request.user.is_superuser or request.user.is_staff:
        projects = Pjinfo.objects.filter(status='approved')
        contractors = Crinfo.objects.all()
        base_filter = Q()
    else:
        projects = Pjinfo.objects.filter(status='approved', allowed_users=request.user)
        contractors = Crinfo.objects.filter(allowed_users=request.user)
        base_filter = Q(dwgno__pjno__in=projects, dwgno__ctr__in=contractors)

    # Apply contractor filter
    if contractor_id:
        if request.user.is_superuser or request.user.is_staff:
            selected_contractor = Crinfo.objects.filter(id=contractor_id).first()
        else:
            selected_contractor = Crinfo.objects.filter(id=contractor_id, allowed_users=request.user).first()
        if selected_contractor:
            base_filter &= Q(dwgno__ctr=selected_contractor)

    # Apply search filters
    if search_dwgno:
        base_filter &= Q(dwgno__dwgno__icontains=search_dwgno)
    if search_jointno:
        base_filter &= Q(jointno__icontains=search_jointno)

    # ดึงข้อมูลจากทุกตาราง โดยเริ่มจาก JointInfo เป็นหลัก
    joints = JointInfo.objects.filter(base_filter).select_related(
        'dwgno',
        'dwgno__pjno',
        'dwgno__ctr',
        'spoolno'
    ).order_by('dwgno', 'jointno')

    # ดึงข้อมูล FitupInfo, WeldInfo, Ndtinfo สำหรับ Joint ที่มี
    joint_ids = list(joints.values_list('id', flat=True))
    dwg_ids = list(joints.values_list('dwgno_id', flat=True))
    spool_ids = list(joints.values_list('spoolno_id', flat=True))

    # สร้าง mapping สำหรับข้อมูลที่เกี่ยวข้อง
    fitup_map = {}
    fitups = FitupInfo.objects.filter(
        dwgno_id__in=dwg_ids,
        spoolno_id__in=spool_ids,
        jointno_id__in=joint_ids
    ).select_related('user')
    for fitup in fitups:
        key = (fitup.dwgno_id, fitup.spoolno_id, fitup.jointno_id)
        if key not in fitup_map:
            fitup_map[key] = []
        fitup_map[key].append(fitup)

    weld_map = {}
    welds = WeldInfo.objects.filter(
        dwgno_id__in=dwg_ids,
        spoolno_id__in=spool_ids,
        jointno_id__in=joint_ids
    ).select_related('welder_no1', 'welder_no2', 'welder_no3', 'welder_no4')
    for weld in welds:
        key = (weld.dwgno_id, weld.spoolno_id, weld.jointno_id)
        if key not in weld_map:
            weld_map[key] = []
        weld_map[key].append(weld)

    ndt_map = {}
    ndts = Ndtinfo.objects.filter(
        dwgno_id__in=dwg_ids,
        spoolno_id__in=spool_ids,
        jointno_id__in=joint_ids
    )
    # Apply NDT search filter
    if search_ndtno:
        ndts = ndts.filter(ndt_no__icontains=search_ndtno)
    
    for ndt in ndts:
        key = (ndt.dwgno_id, ndt.spoolno_id, ndt.jointno_id)
        if key not in ndt_map:
            ndt_map[key] = []
        ndt_map[key].append(ndt)

    # ดึงข้อมูล NdtRepinfo สำหรับ NDT ที่มี
    ndt_ids = list(ndts.values_list('id', flat=True))
    ndtrep_map = {}
    ndtreps = NdtRepinfo.objects.filter(ndt_no_id__in=ndt_ids).select_related('report_by')
    # Apply report search filter
    if search_report_no:
        ndtreps = ndtreps.filter(report_no__icontains=search_report_no)
    
    for ndtrep in ndtreps:
        ndt_id = ndtrep.ndt_no_id
        if ndt_id not in ndtrep_map:
            ndtrep_map[ndt_id] = []
        ndtrep_map[ndt_id].append(ndtrep)

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="complete_ndt_info_list.csv"'
    writer = csv.writer(response)
    writer.writerow([
        # Basic Joint Info
        'Joint_ID', 'Project_No', 'Contractor', 'Drawing_No', 'Area_Unit', 'Line_No', 'Line_Class', 'Sheet_No', 'Rev_No',
        'Spool_No', 'Joint_No', 'Joint_Type', 'Size', 'Sch', 'Wall_Thickness', 'Material', 'Material_Grade', 'WPS_No',
        # Fitup Info
        'Fitup_ID', 'Fitup_Date', 'Fitup_By', 'Fitup_Status',
        # Weld Info
        'Weld_ID', 'Welder_No1', 'Deg_of_Weld1', 'Welder_No2', 'Deg_of_Weld2', 'Welder_No3', 'Deg_of_Weld3', 'Welder_No4', 'Deg_of_Weld4', 'Welding_Date', 'VT_Date', 'Weld_Status',
        # NDT Info
        'NDT_ID', 'NDT_No', 'NDT_Method', 'NDT_Date', 'NDT_Result', 'WD_Req_Status', 'NDT_Add_Purpose',
        # NDT Report Info
        'Report_ID', 'Report_No', 'Report_Date', 'Total_Films', 'Accepted_Films', 'Rejected_Films', 'Accept_Percentage', 'Reject_Percentage', 'Report_By'
    ])

    # วนลูปผ่าน Joint ทั้งหมด
    for joint in joints:
        dwg = joint.dwgno
        spool = joint.spoolno
        key = (dwg.id, spool.id if spool else None, joint.id)
        
        # ดึงข้อมูลที่เกี่ยวข้องทั้งหมด
        fitups = fitup_map.get(key, [])
        welds = weld_map.get(key, [])
        ndts = ndt_map.get(key, [])
        
        # สร้างข้อมูลพื้นฐานของ Joint
        basic_data = [
            joint.id,
            getattr(dwg.pjno, 'pjno', '') if dwg and dwg.pjno else '',
            f"{getattr(dwg.ctr, 'sub_con_no', '')} - {getattr(dwg.ctr, 'sub_con_name', '')}" if dwg and dwg.ctr else '',
            getattr(dwg, 'dwgno', '') if dwg else '',
            getattr(dwg, 'areaUnit', '') if dwg else '',
            getattr(dwg, 'lineno', '') if dwg else '',
            getattr(dwg, 'lineclass', '') if dwg else '',
            getattr(dwg, 'shtno', '') if dwg else '',
            getattr(dwg, 'revno', '') if dwg else '',
            getattr(spool, 'spoolno', '') if spool else '',
            getattr(joint, 'jointno', ''),
            getattr(joint, 'jointtype', ''),
            getattr(joint, 'size', ''),
            getattr(joint, 'sch', ''),
            getattr(joint, 'wallthk', ''),
            getattr(joint, 'mats', ''),
            getattr(joint, 'matsgrade', ''),
            getattr(joint.wps_no, 'wps_no', '') if hasattr(joint, 'wps_no') and joint.wps_no else '',
        ]
        
        # ถ้าไม่มีข้อมูลใดๆ เลย แสดงแค่ Joint
        if not fitups and not welds and not ndts:
            writer.writerow(basic_data + [''] * 23)  # เติมคอลัมน์ว่างสำหรับส่วนอื่น
            continue
        
        # สร้างรายการของทุกชุดข้อมูล
        all_combinations = []
        
        # ถ้ามี NDT และ NDT Report ให้แสดงตาม NDT Report
        has_ndt_reports = False
        for ndt in ndts:
            ndtreps = ndtrep_map.get(ndt.id, [])
            if ndtreps:
                has_ndt_reports = True
                for ndtrep in ndtreps:
                    # หา fitup และ weld ที่ตรงกัน (อาจมีหลายรายการ)
                    for fitup in fitups or [None]:
                        for weld in welds or [None]:
                            all_combinations.append((fitup, weld, ndt, ndtrep))
            else:
                # NDT ที่ไม่มี Report
                for fitup in fitups or [None]:
                    for weld in welds or [None]:
                        all_combinations.append((fitup, weld, ndt, None))
        
        # ถ้าไม่มี NDT Report เลย แต่มี fitup/weld
        if not has_ndt_reports and not ndts:
            for fitup in fitups or [None]:
                for weld in welds or [None]:
                    all_combinations.append((fitup, weld, None, None))
        
        # ถ้าไม่มีข้อมูลเลย แสดงแค่ joint
        if not all_combinations:
            all_combinations.append((None, None, None, None))
        
        # เขียนข้อมูลทุกชุด
        for fitup, weld, ndt, ndtrep in all_combinations:
            row_data = basic_data + [
                # Fitup Info
                getattr(fitup, 'id', '') if fitup else '',
                getattr(fitup, 'fitup_date', '') if fitup else '',
                str(getattr(fitup, 'user', '')) if fitup and getattr(fitup, 'user', None) else '',
                getattr(fitup, 'fitup_sts', '') if fitup else '',
                
                # Weld Info
                getattr(weld, 'id', '') if weld else '',
                str(getattr(weld, 'welder_no1', '')) if weld and getattr(weld, 'welder_no1', None) else '',
                getattr(weld, 'deg_of_weld1', '') if weld else '',
                str(getattr(weld, 'welder_no2', '')) if weld and getattr(weld, 'welder_no2', None) else '',
                getattr(weld, 'deg_of_weld2', '') if weld else '',
                str(getattr(weld, 'welder_no3', '')) if weld and getattr(weld, 'welder_no3', None) else '',
                getattr(weld, 'deg_of_weld3', '') if weld else '',
                str(getattr(weld, 'welder_no4', '')) if weld and getattr(weld, 'welder_no4', None) else '',
                getattr(weld, 'deg_of_weld4', '') if weld else '',
                getattr(weld, 'welding_date', '') if weld else '',
                getattr(weld, 'vt_date', '') if weld else '',
                getattr(weld, 'weld_sts', '') if weld else '',
                
                # NDT Info
                getattr(ndt, 'id', '') if ndt else '',
                getattr(ndt, 'ndt_no', '') if ndt else '',
                getattr(ndt, 'ndt_method', '') if ndt else '',
                getattr(ndt, 'ndt_date', '') if ndt else '',
                getattr(ndt, 'ndt_result', '') if ndt else '',
                getattr(ndt, 'wd_pur', '') if ndt else '',
                getattr(ndt, 'ndt_addpurpose', '') if ndt else '',
                
                # NDT Report Info
                getattr(ndtrep, 'id', '') if ndtrep else '',
                getattr(ndtrep, 'report_no', '') if ndtrep else '',
                getattr(ndtrep, 'report_date', '') if ndtrep else '',
                getattr(ndtrep, 'tot_film', '') if ndtrep and ndtrep.tot_film is not None else '',
                getattr(ndtrep, 'tot_accpt', '') if ndtrep and ndtrep.tot_accpt is not None else '',
                getattr(ndtrep, 'tot_reject', '') if ndtrep and ndtrep.tot_reject is not None else '',
                getattr(ndtrep, 'percent_accpt', '') if ndtrep else '',
                getattr(ndtrep, 'percent_reject', '') if ndtrep else '',
                str(getattr(ndtrep, 'report_by', '')) if ndtrep and getattr(ndtrep, 'report_by', None) else '',
            ]
            writer.writerow(row_data)
    
    return response

from django.shortcuts import render, get_object_or_404, redirect
from .models import NdtRepinfo

def ndtrepinfo_file_edit(request, pk):
    report = get_object_or_404(NdtRepinfo, pk=pk)
    if request.method == 'POST' and request.FILES.get('report_file'):
        report.report_file = request.FILES['report_file']
        report.save()
        return redirect('ndtrepinfo_list')  # กลับไปหน้ารายการหลังอัพโหลด
    return render(request, 'ppms/ndtrepinfo_file_edit.html', {'report': report})

#========================================================================================================
# History Sheet List View

from django.contrib.auth.decorators import login_required, permission_required
from django.shortcuts import render
from django.core.paginator import Paginator
from django.db.models import Count
from .models import Pjinfo, Dwginfo, JointInfo

@login_required
@permission_required('ppms.can_view_history_sheet', raise_exception=True)
def historysheet_list(request):
    # Get projects based on user permissions
    if request.user.is_superuser:
        projects = Pjinfo.objects.filter(status='approved')
        allowed_contractors = None  # เห็นทุก contractor
    else:
        projects = Pjinfo.objects.filter(
            status='approved',
            allowed_users=request.user
        )
        from crms.models import Crinfo
        allowed_contractors = Crinfo.objects.filter(allowed_users=request.user)

    context = {
        'projects': projects,
        'selected_project': None,
        'selected_project_id': None,
        'drawings': None,
        'search_dwgno': '',
        'search_lineno': ''
    }

    # Handle project selection
    project_id = request.GET.get('project_id')
    if project_id:
        try:
            # Get selected project
            selected_project = projects.get(id=project_id)
            context['selected_project'] = selected_project  # ส่ง object
            context['selected_project_id'] = selected_project.id

            # Filter drawings by project and contractor permission
            drawings = Dwginfo.objects.filter(pjno=selected_project)
            if not request.user.is_superuser:
                drawings = drawings.filter(ctr__in=allowed_contractors)
            # Get drawings with related weld count (จำนวน weldinfo)
            from ppms.models import WeldInfo
            drawings = drawings.annotate(
                weld_count=Count('weldinfo')
            ).prefetch_related(
                'jointinfo_set',
                'jointinfo_set__weldinfo_set',
                'jointinfo_set__ndtinfo_set',
            ).order_by('dwgno')

            # Apply search filters
            search_dwgno = request.GET.get('search_dwgno', '').strip()
            search_lineno = request.GET.get('search_lineno', '').strip()

            if search_dwgno:
                drawings = drawings.filter(dwgno__icontains=search_dwgno)
                context['search_dwgno'] = search_dwgno

            if search_lineno:
                drawings = drawings.filter(lineno__icontains=search_lineno)
                context['search_lineno'] = search_lineno

            # Pagination
            paginator = Paginator(drawings, 8)
            page_number = request.GET.get('page')
            page_obj = paginator.get_page(page_number)
            context['drawings'] = page_obj

        except Pjinfo.DoesNotExist:
            messages.error(request, f"Project with ID {project_id} not found")
        except Exception as e:
            messages.error(request, f"Error: {str(e)}")

    return render(request, 'ppms/historysheet_list.html', context)



from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.contrib import messages
from reportlab.lib.pagesizes import landscape, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from datetime import datetime
import io
from ppms.models import Dwginfo, JointInfo, Ndtinfo, FitupInfo, NdtRepinfo,SpoolInfo, WeldInfo
from reportlab.platypus import Image, Table, TableStyle
from reportlab.lib.pagesizes import landscape, A4
from reportlab.platypus import Image, Table, TableStyle, SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

 
def generate_history_sheet(request):
    if request.method != 'POST':
        messages.error(request, 'Invalid request method')
        return redirect('historysheet_list')

    # Get selected drawing
    selected_drawing_id = request.POST.get('selected_drawing')  # รับค่าจาก radio button
    if not selected_drawing_id:
        messages.error(request, 'No drawing selected')
        return redirect('historysheet_list')

    # Get drawing info
    drawing = get_object_or_404(Dwginfo, id=selected_drawing_id)

   # สร้างเอกสาร PDF
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=landscape(A4), rightMargin=30, leftMargin=80, topMargin=30, bottomMargin=30)
    doc = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        rightMargin=30,
        leftMargin=30,  # ปรับขอบซ้ายเหลือ 5 มม. (14 point)
        topMargin=30,
        bottomMargin=30
    )
    elements = []
    styles = getSampleStyleSheet()  # ต้องประกาศ styles ก่อน

    # โหลดโลโก้
    logo_left_path = os.path.join(settings.BASE_DIR, 'static', 'images', 'oneteam.png')
    logo_right_path = os.path.join(settings.BASE_DIR, 'static', 'images', 'oneteamwhite.png')

    logo_left = Image(logo_left_path, width=75, height=33)
    logo_right = Image(logo_right_path, width=80, height=40)

    # สร้างตารางหัวเรื่องให้อยู่ตรงกลางระหว่างโลโก้ทั้งสอง
    center_title_style = ParagraphStyle(
    name='CenterTitle',
    parent=styles['Title'],
    alignment=1  # 0=LEFT, 1=CENTER, 2=RIGHT
    )

    header_table = Table([
        [logo_left, Paragraph("TRACEABILITY SHEET RECORD", center_title_style),logo_right,]
    ], colWidths=[100, 580, 100])

    # กำหนด Style 
    header_table.setStyle(TableStyle([
        ('ALIGN', (2, 0), (2, 0), 'LEFT'),
        ('ALIGN', (1, 0), (1, 0), 'CENTER'),
        ('ALIGN', (2, 0), (2, 0), 'RIGHT'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))

    elements.append(header_table)



    weldinfo_first = WeldInfo.objects.filter(dwgno=drawing).first()
    if weldinfo_first and weldinfo_first.welder_no1 and hasattr(weldinfo_first.welder_no1, 'crid') and weldinfo_first.welder_no1.crid:
        contractor_name = getattr(weldinfo_first.welder_no1.crid, 'sub_con_name', '-')
    else:
        contractor_name = '-'

    # ดึง Testpackage No จาก SpoolInfo (ถ้ามี)
    spoolinfo_first = SpoolInfo.objects.filter(dwgno=drawing).first()
    tpno = getattr(spoolinfo_first, 'tpno', '-') if spoolinfo_first else '-'

    export_by = request.user
    if hasattr(export_by, 'get_full_name') and export_by.get_full_name():
        export_by_name = export_by.get_full_name()
    elif hasattr(export_by, 'username'):
        export_by_name = export_by.username
    else:
        export_by_name = '-'

    header_data = [
        [
            Paragraph(f"Project: {drawing.pjno}", styles['Normal']),
            Paragraph(f"Subcontractor: {contractor_name}", styles['Normal']),
            Paragraph(f"Testpackage No: {tpno}", styles['Normal']),
        ],
        [
            Paragraph(f"Drawing No: {drawing.dwgno}", styles['Normal']),
            Paragraph(f"Sheet No: {drawing.shtno}", styles['Normal']),
            Paragraph(f"Revision No: {drawing.revno}", styles['Normal']),
        ],
        [
           
            Paragraph(f"Line No: {drawing.lineno}", styles['Normal']),
            Paragraph(f"Line Class: {drawing.lineclass}", styles['Normal']),
            Paragraph(
    f"<b>Date:</b> {datetime.now().strftime('%d-%m-%Y')} &nbsp;&nbsp; <b>Created By:</b> {export_by_name}",
    styles['Normal']
)
        ]
    ]
    header_table = Table(header_data, colWidths=[360, 180, 220])
    header_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        # Optional: add border
        ('BOX', (0, 0), (-1, -1), 0.25, colors.black),
        ('INNERGRID', (0, 0), (-1, -1), 0.25, colors.grey),
    ]))
    elements.append(header_table)
    # Add more spacing before the table
    #elements.append(Paragraph("<br/><br/>", styles['Normal']))
# ...existing code...

    # Get joints for this drawing
    joint = JointInfo.objects.filter(
        dwgno=drawing
    ).select_related(
        'spoolno',
        'dwgno',
        'wps_no',
    ).prefetch_related(
        'weldinfo_set',
        'weldinfo_set__welder_no1',
        'weldinfo_set__welder_no2',
        'weldinfo_set__welder_no3',
        'weldinfo_set__welder_no4',
        'ndtinfo_set'
    ).order_by('jointno')


   # ดึง Ndtinfo ทั้งหมดที่อยู่ใน drawing นี้ พร้อม prefetch NdtRepinfo
    ndtinfos = Ndtinfo.objects.filter(dwgno=drawing).select_related(
        'jointno', 'spoolno', 'welder_no1', 'welder_no2', 'welder_no3', 'welder_no4'
    ).prefetch_related('ndtrepinfo')


    wrap_style = ParagraphStyle(
        name='Wrap',
        fontName='Helvetica',
        fontSize=8,
        leading=10,
        wordWrap='CJK',
    )

    data = [
        Paragraph('LC', wrap_style),
        Paragraph('JN', wrap_style),
        Paragraph('JT', wrap_style),
        Paragraph('Size', wrap_style),
        Paragraph('Sch', wrap_style),
        Paragraph('Thk', wrap_style),
        Paragraph('SPN', wrap_style),
        Paragraph('WPS No', wrap_style),
        Paragraph('Heat-1', wrap_style),
        Paragraph('Heat-2', wrap_style),
        Paragraph('Welder', wrap_style),
        Paragraph('VT-Date', wrap_style),
        Paragraph('Metd', wrap_style),
        Paragraph('RepNo', wrap_style),
        Paragraph('Result', wrap_style),
        Paragraph('WD Req Status', wrap_style),
        Paragraph('Req Pur', wrap_style),
    ]
    data = [data]

    # --- รวมข้อมูล NDT ที่มี ---
    ndt_joint_ids = set()
    for ndtinfo in ndtinfos:
        joint = ndtinfo.jointno
        ndt_joint_ids.add(joint.id)
        weldinfo = joint.weldinfo_set.first() if hasattr(joint, 'weldinfo_set') else None
        fitupinfo = FitupInfo.objects.filter(jointno=joint).first()
        repnos = [rep.report_no for rep in ndtinfo.ndtrepinfo.all()]
        repno_str = "\n".join(repnos) if repnos else '-'
        wps_no = getattr(joint, 'wps_no', '-') or '-'
        wd_pur = getattr(ndtinfo, 'wd_pur', '-') or '-'
        ndt_addpurpose = getattr(ndtinfo, 'ndt_addpurpose', '-') or '-'

        def format_float(val):
            try:
                f = float(val)
                if f.is_integer():
                    return str(int(f))
                else:
                    return f"{f:.2f}"
            except Exception:
                return str(val) if val else "-"

        size_str = format_float(getattr(joint, 'size', '-'))
        sch_str = format_float(getattr(joint, 'sch', '-'))

        welder_list = []
        if weldinfo:
            for i in range(1, 5):
                welder = getattr(weldinfo, f'welder_no{i}', None)
                if welder and hasattr(welder, 'welderno'):
                    welder_list.append(welder.welderno)
        welder_str = "\n".join(welder_list) if welder_list else "-"

        vt_date = "-"
        if weldinfo and getattr(weldinfo, 'welding_date', None):
            vt_date = weldinfo.welding_VTdate.strftime('%d-%m-%Y') if weldinfo.welding_VTdate else "-"

        data.append([
            getattr(joint, 'weld_location', '-'),
            getattr(joint, 'jointno', '-'),
            getattr(joint, 'jointtype', '-'),
            size_str,
            getattr(joint, 'sch', '-'),
            getattr(joint, 'wallthk', '-'),
            getattr(joint.spoolno, 'spoolno', '-') if hasattr(joint, 'spoolno') else '-',
            Paragraph(str(wps_no), wrap_style),
            fitupinfo.mh1 if fitupinfo else '-',
            fitupinfo.mh2 if fitupinfo else '-',
            welder_str,
            vt_date,
            ndtinfo.ndt_method if ndtinfo else '-',
            repno_str,
            ndtinfo.ndt_result if ndtinfo else '-',
            Paragraph(str(wd_pur), wrap_style),
            Paragraph(str(ndt_addpurpose), wrap_style)
        ])

    # --- เพิ่ม WeldInfo ที่ไม่มี NDT ---
    weldinfos = WeldInfo.objects.filter(dwgno=drawing)
    for weld in weldinfos:
        # ถ้า joint นี้ไม่มี NDT
        if weld.jointno.id not in ndt_joint_ids:
            joint = weld.jointno
            fitupinfo = FitupInfo.objects.filter(jointno=joint).first()
            wps_no = getattr(joint, 'wps_no', '-') or '-'
            def format_float(val):
                try:
                    f = float(val)
                    if f.is_integer():
                        return str(int(f))
                    else:
                        return f"{f:.2f}"
                except Exception:
                    return str(val) if val else "-"
            size_str = format_float(getattr(joint, 'size', '-'))
            sch_str = format_float(getattr(joint, 'sch', '-'))
            welder_list = []
            for i in range(1, 5):
                welder = getattr(weld, f'welder_no{i}', None)
                if welder and hasattr(welder, 'welderno'):
                    welder_list.append(welder.welderno)
            welder_str = "\n".join(welder_list) if welder_list else "-"
            vt_date = weld.welding_VTdate.strftime('%d-%m-%Y') if weld.welding_VTdate else "-"
            data.append([
                getattr(joint, 'weld_location', '-'),
                getattr(joint, 'jointno', '-'),
                getattr(joint, 'jointtype', '-'),
                size_str,
                getattr(joint, 'sch', '-'),
                getattr(joint, 'wallthk', '-'),
                getattr(joint.spoolno, 'spoolno', '-') if hasattr(joint, 'spoolno') else '-',
                Paragraph(str(wps_no), wrap_style),
                fitupinfo.mh1 if fitupinfo else '-',
                fitupinfo.mh2 if fitupinfo else '-',
                welder_str,
                vt_date,
                '-',  # NDT Method
                '-',  # RepNo
                '-',  # NDT Result
                '-',  # WD Req Status
                '-',  # Req Pur
            ])

    col_widths = [40, 30, 30, 30, 30, 30, 30, 50, 60, 60, 70, 60, 40, 60, 40, 50, 50]

    table = Table(data, colWidths=col_widths)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#76C29E")),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (1, 1), 'CENTER'),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.white),
        ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    elements.append(table)

    # ===== เพิ่ม Footer 3 คอลัมน์ =====
    from reportlab.platypus import Spacer

    client_name = getattr(drawing.pjno, 'client', '-') if hasattr(drawing.pjno, 'client') else '-'

    footer_data = [
        [
            Paragraph(f'Subcontractor : {contractor_name}<br/><br/>Name: ____________________<br/><br/>Date: _____________________', styles['Normal']),
            Paragraph('Main Contractor : GCME <br/><br/>Name: ____________________<br/><br/>Date: _____________________', styles['Normal']),
            Paragraph(f'Client : {client_name}<br/><br/>Name: ____________________<br/><br/>Date: _____________________', styles['Normal']),
        ]
    ]
    footer_table = Table(footer_data, colWidths=[220, 220, 220])
    footer_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'BOTTOM'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 20),
    ]))
    elements.append(Spacer(1, 30))
    elements.append(footer_table)

    # Build PDF (ใหม่)
    doc.build(elements)
    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    filename = f"history_sheet_{drawing.dwgno}_{datetime.now().strftime('%Y%m%d')}.pdf"
    response['Content-Disposition'] = f'attachment; filename="{filename}"'

    return response



#=======================================================================================================
# สร้าง QR Code สำหรับ SpoolInfo และแสดงในหน้าเว็บ
from django.shortcuts import render, get_object_or_404
from django.http import HttpResponse
from .models import Pjinfo, Dwginfo, SpoolInfo, qrspinfo
from django.contrib.auth.decorators import login_required, permission_required
from io import BytesIO
from reportlab.platypus import SimpleDocTemplate, Paragraph, Image
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
import qrcode

from django.core.paginator import Paginator

@login_required
@permission_required('ppms.can_generate_qrspinfo', raise_exception=True)
def qrcode_spool_list(request):
    if request.user.is_superuser:
        projects = Pjinfo.objects.all()
    else:
        projects = Pjinfo.objects.filter(allowed_users=request.user)

    selected_project = request.GET.get('project_id')
    search_dwgno = request.GET.get('search_dwgno', '').strip()
    spools = None

    if selected_project:
        if not request.user.is_superuser:
            project = get_object_or_404(Pjinfo, id=selected_project, allowed_users=request.user)
        else:
            project = get_object_or_404(Pjinfo, id=selected_project)

        spools = SpoolInfo.objects.filter(dwgno__pjno=project).select_related('dwgno')

        if search_dwgno:
            spools = spools.filter(dwgno__dwgno__icontains=search_dwgno)

        # ดึง qrsp ทั้งหมดที่เกี่ยวข้องกับ spools
        from .models import qrsp
        qrsp_data = {qr.spoolno_id: qr for qr in qrsp.objects.filter(spoolno_id__in=spools.values_list('id', flat=True))}
        for spool in spools:
            spool.qr_data = qrsp_data.get(spool.id)

        paginator = Paginator(spools, 8)
        page_number = request.GET.get('page')
        spools = paginator.get_page(page_number)

    context = { 
        'projects': projects,
        'selected_project': selected_project,
        'spools': spools,
    }
    return render(request, 'ppms/qrcode_spool_list.html', context)

from django.shortcuts import get_object_or_404
from reportlab.lib.pagesizes import A4
from reportlab.platypus import Table, TableStyle
from reportlab.lib import colors
from io import BytesIO
from reportlab.platypus import SimpleDocTemplate, Image, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
import qrcode
from django.http import HttpResponse

from reportlab.lib.pagesizes import A4
from reportlab.platypus import Table, TableStyle
from reportlab.lib import colors
from django.db.models import F


@login_required
@permission_required('ppms.can_generate_qrspinfo', raise_exception=True)
def export_qrcode_pdf(request):
    if request.method != 'POST':
        return HttpResponse("Invalid request method", status=405)

    selected_spools = request.POST.getlist('selected_spools')
    if not selected_spools:
        return HttpResponse("No spools selected", status=400)

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []

    # สร้างตารางสำหรับจัดเรียง QR Code
    data = []
    row = []

    for index, spool_id in enumerate(selected_spools):
        spool = get_object_or_404(SpoolInfo, id=spool_id)

        # สร้างข้อมูล QR Code
        qr_data = f"Project: {spool.dwgno.pjno.pjno}\nDrawing: {spool.dwgno.dwgno}\nSpool: {spool.spoolno}"
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(qr_data)
        qr.make(fit=True)
        qr_image = qr.make_image(fill_color="black", back_color="white")

        # บันทึก QR Code เป็นรูปภาพ
        img_buffer = BytesIO()
        qr_image.save(img_buffer, format='PNG')
        img_buffer.seek(0)

        # สร้าง Image สำหรับ QR Code
        qr_img = Image(img_buffer, width=75, height=75)  # ขนาด QR Code 100x100 points

        # เพิ่ม QR Code ลงในแถว
        row.append(qr_img)

        # จัดแถวละ 4 QR Codes
        if (index + 1) % 4 == 0:
            data.append(row)
            row = []

    # เพิ่มแถวสุดท้ายหากมี QR Code เหลือ
    if row:
        data.append(row)

    # สร้างตาราง QR Code
    table = Table(data, colWidths=[80, 80, 80, 80], rowHeights=[80] * len(data))
    table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
    ]))

    elements.append(table)

    # สร้าง PDF
    doc.build(elements)
    buffer.seek(0)

    # ส่ง PDF เป็น response
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="QR_Codes.pdf"'
    return response


@login_required
@permission_required('ppms.can_generate_qrspinfo', raise_exception=True)
def qrsp_export_csv(request):
    """
    Export QR Code Spool List data to CSV with selected spools
    """
    from .models import qrsp
    
    # รับข้อมูลจาก POST request
    if request.method == 'POST':
        selected_spool_ids = request.POST.getlist('selected_spools')
        project_id = request.POST.get('project_id')
        search_dwgno = request.POST.get('search_dwgno', '').strip()
    else:
        # Fallback สำหรับ GET request (export ทั้งหมด)
        selected_spool_ids = []
        project_id = request.GET.get('project_id')
        search_dwgno = request.GET.get('search_dwgno', '').strip()
    
    # Filter projects based on user permissions
    if request.user.is_superuser:
        projects = Pjinfo.objects.all()
    else:
        projects = Pjinfo.objects.filter(allowed_users=request.user)

    spools = None

    if project_id:
        if not request.user.is_superuser:
            project = get_object_or_404(Pjinfo, id=project_id, allowed_users=request.user)
        else:
            project = get_object_or_404(Pjinfo, id=project_id)

        spools = SpoolInfo.objects.filter(dwgno__pjno=project).select_related('dwgno')

        # กรองตาม selected spools หากมีการเลือก
        if selected_spool_ids:
            spools = spools.filter(id__in=selected_spool_ids)
        
        if search_dwgno:
            spools = spools.filter(dwgno__dwgno__icontains=search_dwgno)

        # ดึง qrsp data
        qrsp_data = {qr.spoolno_id: qr for qr in qrsp.objects.filter(spoolno_id__in=spools.values_list('id', flat=True))}
        for spool in spools:
            spool.qr_data = qrsp_data.get(spool.id)
    else:
        # ถ้าไม่ได้เลือก project ให้ return empty CSV
        spools = SpoolInfo.objects.none()

    # Create CSV response
    response = HttpResponse(content_type='text/csv')
    project_name = project.pjno if project_id and 'project' in locals() else 'all_projects'
    selected_text = 'selected' if selected_spool_ids else 'all'
    response['Content-Disposition'] = f'attachment; filename="qrcode_spool_list_{project_name}_{selected_text}.csv"'
    
    # Create CSV writer
    writer = csv.writer(response)
    
    # Write header
    writer.writerow([
        'ID',
        'Project No',
        'Project Name',
        'Drawing No',
        'Spool No',
        'Paint Code',
        'Spool Status',
        'Spool Paint Status',
        'Spool Location',
        'Latitude',
        'Longitude',
        'QR Created At',
        'QR Updated At',
        'QR Created By',
        'QR Updated By'
    ])
    
    # Write data rows
    for spool in spools:
        qr_data = getattr(spool, 'qr_data', None)
        writer.writerow([
            spool.id,
            getattr(spool.dwgno.pjno, 'pjno', '') if spool.dwgno and spool.dwgno.pjno else '',
            getattr(spool.dwgno.pjno, 'pjname', '') if spool.dwgno and spool.dwgno.pjno else '',
            getattr(spool.dwgno, 'dwgno', '') if spool.dwgno else '',
            spool.spoolno,
            getattr(spool.dwgno, 'paintcode', '') if spool.dwgno else '',
            getattr(qr_data, 'sp_sts', '-') if qr_data else '-',
            getattr(qr_data, 'paint_sts', '-') if qr_data else '-',
            getattr(qr_data, 'sp_location', '-') if qr_data else '-',
            getattr(qr_data, 'latitude', '-') if qr_data else '-',
            getattr(qr_data, 'longitude', '-') if qr_data else '-',
            getattr(qr_data, 'created_at', '') if qr_data else '',
            getattr(qr_data, 'updated_at', '') if qr_data else '',
            getattr(qr_data, 'created_by', '') if qr_data else '',
            getattr(qr_data, 'updated_by', '') if qr_data else '',
        ])
    
    return response
#=======================================================================================================
# สร้าง QR Code และแสดงผลในหน้าเว็บ


from django.core.paginator import Paginator
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib import messages
from .models import insrqinfo, Dwginfo, Pjinfo
from .forms import InsrqinfoForm
from django.http import JsonResponse

@login_required
@permission_required('ppms.can_view_insrqinfo', raise_exception=True)
def insrqinfo_list(request):
    from crms.models import Crinfo

    # Filter projects and contractors by user permission
    if request.user.is_superuser or request.user.is_staff:
        projects = Pjinfo.objects.filter(status='approved')
        contractors = Crinfo.objects.all()
        insrqinfos = insrqinfo.objects.all()
    else:
        projects = Pjinfo.objects.filter(status='approved', allowed_users=request.user)
        contractors = Crinfo.objects.filter(allowed_users=request.user)
        # User เห็นเฉพาะรายการที่ตัวเองสร้าง
        insrqinfos = insrqinfo.objects.filter(
            lineclass__pjno__in=projects,
            lineclass__ctr__in=contractors,
            created_by=request.user
        )

    # Contractor filter (GET param: contractor)
    contractor_id = request.GET.get('contractor')
    selected_contractor = None
    if contractor_id:
        if request.user.is_superuser or request.user.is_staff:
            selected_contractor = Crinfo.objects.filter(id=contractor_id).first()
        else:
            selected_contractor = Crinfo.objects.filter(id=contractor_id, allowed_users=request.user).first()
        if selected_contractor:
            insrqinfos = insrqinfos.filter(lineclass__ctr=selected_contractor)

    selected_project = None

    # Pagination: 8 items per page
    paginator = Paginator(insrqinfos.order_by('-id'), 8)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    unique_contractors = []
    seen = set()
    for ins in insrqinfos:
        ctr = getattr(ins.lineclass, 'ctr', None)
        if ctr and ctr.id not in seen:
            unique_contractors.append(ctr)
            seen.add(ctr.id)

    # ...ใน context เพิ่ม...
    context = {
        'projects': projects,
        'contractors': contractors,
        'selected_contractor': selected_contractor,
        'show_contractor': contractors.count() > 1,
        'insrqinfos': page_obj,
        'selected_project': selected_project,
        'page_obj': page_obj,
        'unique_contractors': unique_contractors,  # <<--- เพิ่มบรรทัดนี้
    }
    return render(request, 'ppms/insrqinfo_list.html', context)

from django.db.models import Prefetch

from django.urls import reverse

@login_required
@permission_required('ppms.can_add_insrqinfo', raise_exception=True)
def insrqinfo_create(request):
    from crms.models import Crinfo 

    project_id = request.GET.get('project_id')

    # Superuser: select project first if not provided
    if request.user.is_superuser and not project_id:
        projects = Pjinfo.objects.filter(status='approved')
        if request.method == 'POST':
            project_id = request.POST.get('project_id')
            if not project_id:
                messages.error(request, 'Please select a project before adding an inspection.')
            else:
                return redirect(f"{reverse('insrqinfo_create')}?project_id={project_id}")
        return render(request, 'ppms/insrqinfo_select_project.html', {'projects': projects})

    # Normal user: must have project_id
    if not project_id:
        messages.error(request, 'Please select a project before adding an inspection.')
        return redirect('insrqinfo_list')

    # Get project and check permission
    try:
        if request.user.is_superuser:
            selected_project = Pjinfo.objects.get(id=project_id, status='approved')
        else:
            selected_project = Pjinfo.objects.get(id=project_id, status='approved', allowed_users=request.user)
    except Pjinfo.DoesNotExist:
        messages.error(request, 'The selected project does not exist or you do not have permission.')
        return redirect('insrqinfo_list')

    # Filter contractors for this project and user
    if request.user.is_superuser or request.user.is_staff:
        contractors = Crinfo.objects.filter(dwginfo__pjno=selected_project).distinct()
    else:
        contractors = Crinfo.objects.filter(
            dwginfo__pjno=selected_project,
            allowed_users=request.user
        ).distinct()

    # Contractor selection logic
    selected_contractor_id = request.POST.get('contractor_id') if request.method == 'POST' else request.GET.get('contractor_id')
    if contractors.count() == 1:
        selected_contractor = contractors.first()
    else:
        selected_contractor = contractors.filter(id=selected_contractor_id).first() if selected_contractor_id else None

    # Filter Dwginfo (lineclass) for allowed project and selected contractor only
    allowed_dwginfo = Dwginfo.objects.none()
    allowed_lineclasses = []
    if selected_contractor:
        allowed_dwginfo = Dwginfo.objects.filter(
            pjno=selected_project,
            ctr=selected_contractor
        ).distinct()
        allowed_lineclasses = allowed_dwginfo.values_list('lineclass', flat=True).distinct()

    if request.method == 'POST' and project_id:
        form = InsrqinfoForm(
            request.POST, request.FILES,
            allowed_lineclasses=allowed_lineclasses,
            selected_project=selected_project,
            selected_contractor=selected_contractor
        )
        if form.is_valid():
            insrqinfo_instance = form.save(commit=False)
            insrqinfo_instance.created_by = request.user
            insrqinfo_instance.created_at = timezone.now()
            insrqinfo_instance.save()
            messages.success(request, 'Inspection Request created successfully.')
            return redirect('insrqinfo_list')
    else:
        form = InsrqinfoForm(
            allowed_lineclasses=allowed_lineclasses,
            selected_project=selected_project,
            selected_contractor=selected_contractor
        )

    return render(request, 'ppms/insrqinfo_form.html', {
        'form': form,
        'selected_project': selected_project,
        'contractors': contractors,
        'selected_contractor': selected_contractor,
        'require_contractor_select': contractors.count() > 1,
    })

 


@login_required
@permission_required('ppms.can_edit_insrqinfo', raise_exception=True)
def insrqinfo_update(request, pk):
    insrqinfo_instance = get_object_or_404(insrqinfo, pk=pk)
    selected_project = insrqinfo_instance.lineclass.pjno  # ดึงโปรเจ็กต์ที่สัมพันธ์กับ lineclass

    if request.method == 'POST':
        form = InsrqinfoForm(request.POST, instance=insrqinfo_instance)
        if form.is_valid():
            insrqinfo_instance = form.save(commit=False)
            insrqinfo_instance.updated_by = request.user  # บันทึกผู้แก้ไข
            insrqinfo_instance.updated_at = timezone.now()  # บันทึกวันที่แก้ไข
            form.save()
            messages.success(request, 'Inspection Request updated successfully.')
            return redirect('insrqinfo_list')
    else: 
        form = InsrqinfoForm(instance=insrqinfo_instance)
        # กรอง lineclass ตามโปรเจ็กต์ที่สัมพันธ์กับ insrqinfo
        form.fields['lineclass'].queryset = Dwginfo.objects.filter(pjno=selected_project)

    return render(request, 'ppms/insrqinfo_form.html', {'form': form, 'selected_project': selected_project})



@login_required
@permission_required('ppms.can_delete_insrqinfo', raise_exception=True)
def insrqinfo_delete(request, pk):
    insrqinfo_instance = get_object_or_404(insrqinfo, pk=pk)
    if request.method == 'POST':
        insrqinfo_instance.delete()
        messages.success(request, 'Inspection Request deleted successfully.')
        return redirect('insrqinfo_list')
    return render(request, 'ppms/insrqinfo_confirm_delete.html', {'insrqinfo': insrqinfo_instance})


from django.http import JsonResponse

@login_required
def get_lineclass_by_project(request):
    project_id = request.GET.get('project_id')
    if project_id:
        lineclasses = Dwginfo.objects.filter(pjno_id=project_id).values('id', 'lineclass')
        data = [{'id': lc['id'], 'lineclass': lc['lineclass']} for lc in lineclasses]
        return JsonResponse(data, safe=False)
    return JsonResponse({'error': 'Invalid project_id'}, status=400)


 


#========================================================================================
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, permission_required
from .models import qrsp, SpoolInfo
from .forms import QrSpForm

@login_required
@permission_required('ppms.can_view_qrsp', raise_exception=True)
def qrsp_list(request):
    # ดึงรายการโปรเจกต์ที่ผู้ใช้ได้รับอนุญาต
    from crms.models import Crinfo
    if request.user.is_superuser:
        projects = Pjinfo.objects.all()
        allowed_contractors = Crinfo.objects.all()
    else:
        projects = Pjinfo.objects.filter(allowed_users=request.user)
        allowed_contractors = Crinfo.objects.filter(allowed_users=request.user)

    selected_project = request.GET.get('project_id')
    search_dwgno = request.GET.get('search_dwgno', '').strip()
    search_spoolno = request.GET.get('search_spoolno', '').strip()
    spool_list = None

    if selected_project:
        if not request.user.is_superuser:
            project = get_object_or_404(Pjinfo, id=selected_project, allowed_users=request.user)
        else:
            project = get_object_or_404(Pjinfo, id=selected_project)

        # ดึงรายการ dwgno และ spoolno ตามโปรเจกต์และ contractor ที่ user มีสิทธิ์
        spool_list = SpoolInfo.objects.filter(
            dwgno__pjno=project,
            dwgno__ctr__in=allowed_contractors
        ).select_related('dwgno')

        # กรองตาม dwgno หากมีการค้นหา
        if search_dwgno:
            spool_list = spool_list.filter(dwgno__dwgno__icontains=search_dwgno)
        # กรองตาม spoolno หากมีการค้นหา
        if search_spoolno:
            spool_list = spool_list.filter(spoolno__icontains=search_spoolno)

        # เชื่อมโยงข้อมูล qrsp กับ spool_list
        qrsp_data = {qr.spoolno_id: qr for qr in qrsp.objects.all()}
        for spool in spool_list:
            spool.qr_data = qrsp_data.get(spool.id)  # เชื่อมโยงข้อมูล qrsp กับ spool

        # ใช้ Paginator เพื่อแบ่งหน้า
        paginator = Paginator(spool_list, 8)  # แสดง 10 รายการต่อหน้า
        page_number = request.GET.get('page')
        spool_list = paginator.get_page(page_number)

    context = {
        'projects': projects,
        'selected_project': selected_project,
        'spool_list': spool_list,
    }
    return render(request, 'ppms/qrsp_list.html', context)

@login_required
@permission_required('ppms.can_add_qrsp', raise_exception=True)
def qrsp_create(request):
    spool_id = request.GET.get('spool_id')
    project_id = request.GET.get('project_id') or request.POST.get('project_id')
    search_dwgno = request.GET.get('search_dwgno') or request.POST.get('search_dwgno')
    page = request.GET.get('page') or request.POST.get('page')
    spool = get_object_or_404(SpoolInfo, id=spool_id)

    if request.method == 'POST':
        form = QrSpForm(request.POST, dwgno=spool.dwgno, user=request.user)
        if form.is_valid():
            qrsp_instance = form.save(commit=False)
            qrsp_instance.created_by = request.user  # บันทึกผู้ใช้ที่สร้าง
            qrsp_instance.created_at = timezone.now()  # บันทึกวันที่สร้าง
            qrsp_instance.user = request.user  # บันทึกผู้ใช้ที่สร้าง
            qrsp_instance.spoolno = spool  # เชื่อมโยงกับ SpoolInfo
            qrsp_instance.dwgno = spool.dwgno  # เชื่อมโยงกับ Dwginfo
            qrsp_instance.save()
            url = '/drawings/qrsp/'
            params = []
            if project_id:
                params.append(f'project_id={project_id}')
            if search_dwgno:
                params.append(f'search_dwgno={search_dwgno}')
            if page:
                params.append(f'page={page}')
            if params:
                url += '?' + '&'.join(params)
            return redirect(url)  # กลับไปยังหน้ารายการพร้อม query string เดิม
    else:
        form = QrSpForm(initial={'spoolno': spool, 'dwgno': spool.dwgno}, dwgno=spool.dwgno, user=request.user)  # ตั้งค่าเริ่มต้นสำหรับฟอร์ม
    return render(request, 'ppms/qrsp_form.html', {'form': form})
# ทำแบบเดียวกันกับ qrsp_update และ qrsp_delete

@login_required
@permission_required('ppms.can_edit_qrsp', raise_exception=True)
def qrsp_update(request, pk):
    instance = get_object_or_404(qrsp, pk=pk)
    project_id = request.GET.get('project_id') or request.POST.get('project_id')
    search_dwgno = request.GET.get('search_dwgno') or request.POST.get('search_dwgno')
    page = request.GET.get('page') or request.POST.get('page')
    if request.method == 'POST':
        form = QrSpForm(request.POST, instance=instance)
        if form.is_valid():
            qrsp_instance = form.save(commit=False)
            qrsp_instance.updated_by = request.user
            qrsp_instance.updated_at = timezone.now()
            form.save()
            url = '/drawings/qrsp/'
            params = []
            if project_id:
                params.append(f'project_id={project_id}')
            if search_dwgno:
                params.append(f'search_dwgno={search_dwgno}')
            if page:
                params.append(f'page={page}')
            if params:
                url += '?' + '&'.join(params)
            return redirect(url)
    else:
        form = QrSpForm(instance=instance)
    return render(request, 'ppms/qrsp_form.html', {'form': form, 'project_id': project_id, 'search_dwgno': search_dwgno, 'page': page})

@login_required
@permission_required('ppms.can_delete_qrsp', raise_exception=True)
def qrsp_delete(request, pk):
    instance = get_object_or_404(qrsp, pk=pk)
    project_id = request.GET.get('project_id') or request.POST.get('project_id')
    search_dwgno = request.GET.get('search_dwgno') or request.POST.get('search_dwgno')
    page = request.GET.get('page') or request.POST.get('page')
    if request.method == 'POST':
        instance.delete()
        url = '/drawings/qrsp/'
        params = []
        if project_id:
            params.append(f'project_id={project_id}')
        if search_dwgno:
            params.append(f'search_dwgno={search_dwgno}')
        if page:
            params.append(f'page={page}')
        if params:
            url += '?' + '&'.join(params)
        return redirect(url)
    return render(request, 'ppms/qrsp_confirm_delete.html', {'object': instance, 'project_id': project_id, 'search_dwgno': search_dwgno, 'page': page})

from reportlab.lib.pagesizes import A4
from reportlab.platypus import Table, TableStyle
from reportlab.lib import colors
from io import BytesIO
from reportlab.platypus import SimpleDocTemplate, Image
from reportlab.lib.units import cm
import qrcode
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from .models import SpoolInfo
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import Paragraph, Spacer

@login_required
@permission_required('ppms.can_generate_qrspinfo', raise_exception=True)
def export_qrcode_pdf(request):
    if request.method != 'POST':
        return HttpResponse("Invalid request method", status=405)

    selected_spools = request.POST.getlist('selected_spools')
    if not selected_spools:
        return HttpResponse("No spools selected", status=400)

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []

    # สร้างตารางสำหรับจัดเรียง QR Code
    data = []
    row = []

    styles = getSampleStyleSheet()
    text_style = ParagraphStyle(
        name='SpoolInfo',
        fontName='Helvetica',
        fontSize=8,
        alignment=1,  # Center
        leading=10,
        spaceBefore=4,
        spaceAfter=4,
    )

    for index, spool_id in enumerate(selected_spools):
        spool = get_object_or_404(SpoolInfo, id=spool_id)
        

        # สร้างข้อมูล QR Code
        qr_data = f"Project: {spool.dwgno.pjno.pjno}\nDrawing: {spool.dwgno.dwgno}\nSpool: {spool.spoolno}"
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=2,
            border=1,
        )
        qr.add_data(qr_data)
        qr.make(fit=True)
        qr_image = qr.make_image(fill_color="black", back_color="white")
        img_buffer = BytesIO()
        qr_image.save(img_buffer, format='PNG')
        img_buffer.seek(0)
        qr_img = Image(img_buffer, width=2 * cm, height=2 * cm)

        # สร้างข้อความข้อมูล
        info_text = (
            f"Project: {spool.dwgno.pjno.pjno}<br/>"
            f"Drawing: {spool.dwgno.dwgno}<br/>"
            f"Spool: {spool.spoolno}<br/>"
           
        )
        text_para = Paragraph(info_text, text_style)

        # สร้าง cell แบบแนวตั้ง (QR + ข้อความ)
        cell = Table(
            [[qr_img], [Spacer(1, 8)], [text_para]],
            colWidths=[2 * cm + 0.5 * cm],
            rowHeights=[2 * cm, 0.1 * cm, None],
            style=TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
                ('TOPPADDING', (0, 0), (-1, -1), 2),
            ])
        )

        row.append(cell)
        if (index + 1) % 4 == 0:
            data.append(row)
            row = []

    # เพิ่มแถวสุดท้ายหากมี QR Code เหลือ
    if row:
        data.append(row)

    # สร้างตาราง QR Code พร้อมระยะห่าง 2.5 มม.
    table = Table(data, colWidths=[2 * cm + 0.5 * cm] * 4, rowHeights=[2 * cm + 2.5 * cm] * len(data))
    table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('LEFTPADDING', (0, 0), (-1, -1), 2),
        ('RIGHTPADDING', (0, 0), (-1, -1), 2),
        ('TOPPADDING', (0, 0), (-1, -1), 2),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
    ]))

    elements.append(table)

    # สร้าง PDF
    doc.build(elements)
    buffer.seek(0)

    # ส่ง PDF เป็น response
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="QR_Codes.pdf"'
    return response
#==========================================================================================

from django.shortcuts import render, get_object_or_404, redirect
from .models import DwgFconInfo, Dwginfo, Pjinfo
from .forms import DwgFconInfoForm
from django.core.paginator import Paginator

@login_required 
@permission_required('ppms.can_view_dwgfconinfo', raise_exception=True)
@permission_required('ppms.can_add_dwgfconinfo', raise_exception=True)
def dwgfconinfo_list(request):
    if request.user.is_superuser:
        projects = Pjinfo.objects.filter(status='approved')
    else:
        projects = Pjinfo.objects.filter(status='approved', allowed_users=request.user)

    selected_project = request.GET.get('project_id')
    if not selected_project or selected_project == 'None':
        selected_project = None

    search_dwgno = request.GET.get('search_dwgno', '').strip()
    filter_revision = request.GET.get('filter_revision', '')

    # กรอง Drawing ตามโปรเจคและ contractor ที่ user มีสิทธิ์
    from crms.models import Crinfo
    if request.user.is_superuser:
        allowed_contractors = Crinfo.objects.all()
    else:
        allowed_contractors = Crinfo.objects.filter(allowed_users=request.user)

    if selected_project:
        try:
            if request.user.is_superuser:
                project = get_object_or_404(Pjinfo, id=selected_project, status='approved')
            else:
                project = get_object_or_404(Pjinfo, id=selected_project, status='approved', allowed_users=request.user)
            dwgno_list = Dwginfo.objects.filter(pjno=project, ctr__in=allowed_contractors)
        except (ValueError, Pjinfo.DoesNotExist):
            dwgno_list = Dwginfo.objects.none()
    else:
        dwgno_list = Dwginfo.objects.filter(pjno__in=projects, ctr__in=allowed_contractors)

    # กรองเพิ่มเติม
    if search_dwgno:
        dwgno_list = dwgno_list.filter(dwgno__icontains=search_dwgno)
    if filter_revision == '2+':
        dwgno_list = dwgno_list.filter(dwgfconinfo__version__gte=2).distinct()

    # Pagination
    paginator = Paginator(dwgno_list, 5)
    page_number = request.GET.get('page')
    if not page_number or page_number == 'None':
        page_number = 1
    page_obj = paginator.get_page(page_number)

    if request.method == "POST":
        form = DwgFconInfoForm(request.POST, request.FILES, allowed_dwginfo=dwgno_list)
        if form.is_valid():
            dwgno = form.cleaned_data['dwgno']
            last_document = DwgFconInfo.objects.filter(dwgno=dwgno).order_by('-version').first()
            new_version = (last_document.version + 1) if last_document else 1
            document = form.save(commit=False)
            document.created_by = request.user
            document.created_at = timezone.now()
            document.updated_by = request.user
            document.updated_at = timezone.now()
            document.version = new_version
            document.is_approved = False
            document.save()
            messages.success(request, "Document uploaded successfully and is pending approval.")
            return redirect(f"{request.path}?project_id={selected_project}&page={page_number}")
    else:
        form = DwgFconInfoForm(allowed_dwginfo=dwgno_list)

    context = {
        'projects': projects,
        'selected_project': selected_project,
        'search_dwgno': search_dwgno,
        'dwgno_list': page_obj,
        'form': form,
        'filter_revision': filter_revision,
    }
    return render(request, 'dwgfconinfo/list.html', context)

@login_required
@permission_required('ppms.can_delete_dwgfconinfo', raise_exception=True)
def dwgfconinfo_delete(request, document_id):
    document = get_object_or_404(DwgFconInfo, id=document_id)
    if request.method == "POST":
        document.delete()
        messages.success(request, f"Document version {document.version} has been deleted.")
    
    # รับค่า project_id และ page จาก URL
    project_id = request.GET.get('project_id', '')
    page = request.GET.get('page', 1)
    
    # ส่งกลับไปยังหน้าเดิม
    return redirect(f"/drawings/dwgfconinfo/?project_id={project_id}&page={page}")


from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages

@login_required
@permission_required('ppms.can_approve_dwgfconinfo', raise_exception=True)
def dwgfconinfo_approve(request, document_id):
    # ตรวจสอบว่าเป็น superuser หรือไม่
    if request.user.is_superuser:
        document = get_object_or_404(DwgFconInfo, id=document_id)
    else:
        # ตรวจสอบว่าเอกสารนี้ผู้ใช้มีสิทธิ์เข้าถึงหรือไม่
        document = get_object_or_404(DwgFconInfo, id=document_id, dwgno__pjno__allowed_users=request.user)

    if request.method == "POST":
        document.is_approved = True
        document.approved_by = request.user  # บันทึกผู้อนุมัติเอกสาร
        document.approved_at = timezone.now()
        document.save()
        messages.success(request, f"Document version {document.version} has been approved.")
    
    # รับค่า project_id และ page จาก URL
    project_id = request.GET.get('project_id', '')
    page = request.GET.get('page', 1)
    
    # ส่งกลับไปยังหน้าเดิม
    return redirect(f"/drawings/dwgfconinfo/?project_id={project_id}&page={page}")
#=========================================================================================


from django.shortcuts import render, get_object_or_404, redirect
from .models import InspDoc, Pjinfo # Project คือโมเดลโปรเจคของคุณ
from .forms import InspDocForm
from django.core.paginator import Paginator
from .models import Dwginfo, InspDoc, Pjinfo

@login_required
@permission_required('ppms.can_view_inspdoc', raise_exception=True)
def inspdoc_list(request):
    # กรองโปรเจกต์ตามสิทธิ์ผู้ใช้
    if request.user.is_superuser:
        projects = Pjinfo.objects.filter(status='approved')
        inspdocs = InspDoc.objects.all()
    else:
        projects = Pjinfo.objects.filter(status='approved', allowed_users=request.user)
        # ผู้ใช้ทั่วไปเห็นเฉพาะเอกสารที่ตนเองสร้าง หรือเป็นสมาชิกในโปรเจกต์ที่เกี่ยวข้อง
        inspdocs = InspDoc.objects.filter(
            Q(user=request.user) |  # เอกสารที่ตนเองสร้าง
            Q(created_by=request.user)  # เอกสารที่ตนเองเป็นผู้สร้าง
        ).distinct()

    selected_project = request.GET.get('project_id')
    search_insp_no = request.GET.get('search_insp_no', '').strip()

    # กรองตามการค้นหาหมายเลขเอกสาร
    if search_insp_no:
        inspdocs = inspdocs.filter(insp_no__icontains=search_insp_no)

    # เรียงลำดับตามวันที่สร้างล่าสุด
    inspdocs = inspdocs.order_by('-created_at')

    # Pagination
    paginator = Paginator(inspdocs, 8)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'projects': projects,
        'selected_project': selected_project,
        'inspdoc_list': page_obj,
        'search_insp_no': search_insp_no,
        'page_obj': page_obj,
    }
    return render(request, 'inspdoc_list.html', context)


@login_required
@permission_required('ppms.can_add_inspdoc', raise_exception=True)
def inspdoc_create(request):
    dwgno_id = request.GET.get('dwgno_id')
    dwg = Dwginfo.objects.get(pk=dwgno_id) if dwgno_id else None
    if request.method == 'POST':
        form = InspDocForm(request.POST, request.FILES)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.created_by = request.user  # บันทึกผู้สร้างเอกสาร
            obj.created_at = timezone.now()  # บันทึกวันที่สร้างเอกสาร
            obj.user = request.user
            obj.dwgno = dwg
            obj.user = request.user
            obj.save()
            return redirect('inspdoc_list')  # หรือ redirect ตามต้องการ
    else:
        form = InspDocForm()
    return render(request, 'inspdoc_create.html', {'form': form, 'dwg': dwg})
@login_required
@permission_required('ppms.can_edit_inspdoc', raise_exception=True)
def inspdoc_update(request, pk):
    item = get_object_or_404(InspDoc, pk=pk)
    if request.method == 'POST':
        form = InspDocForm(request.POST, request.FILES, instance=item)
        if form.is_valid():
            item = form.save(commit=False)
            item.updated_by = request.user  # บันทึกผู้แก้ไขเอกสาร
            item.updated_at = timezone.now()  # บันทึกวันที่แก้ไขเอกสาร
            form.save()
            return redirect('inspdoc_list')
    else:
        form = InspDocForm(instance=item)
    return render(request, 'inspdoc_form.html', {'form': form})
@login_required
@permission_required('ppms.can_delete_inspdoc', raise_exception=True)
def inspdoc_delete(request, pk):
    item = get_object_or_404(InspDoc, pk=pk)
    if request.method == 'POST':
        item.delete()
        return redirect('inspdoc_list')
    return render(request, 'inspdoc_delete.html', {'item': item})


from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from .models import InspDoc
@login_required
@permission_required('ppms.can_attach_file_inspdoc', raise_exception=True)
def inspdoc_attach_file(request, pk):
    doc = get_object_or_404(InspDoc, pk=pk)
    if request.method == 'POST' and request.FILES.get('insp_file'):
        doc.insp_file = request.FILES['insp_file']
        doc.save()
        messages.success(request, "File attached successfully.")
    project_id = request.GET.get('project_id', '')
    return redirect(f"{request.META.get('HTTP_REFERER', '/')}?project_id={project_id}")
@login_required
@permission_required('ppms.can_remove_file_inspdoc', raise_exception=True)
def inspdoc_remove_file(request, pk):
    doc = get_object_or_404(InspDoc, pk=pk)
    if request.method == 'POST':
        doc.insp_file.delete(save=False)
        doc.insp_file = None
        doc.save()
        messages.success(request, "File removed successfully.")
    project_id = request.GET.get('project_id', '')
    return redirect(f"{request.META.get('HTTP_REFERER', '/')}?project_id={project_id}")

#==========================================================================================
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, permission_required
from .models import TpdocInfo
from .forms import TpdocInfoForm

@login_required
@permission_required('ppms.can_view_tpdoc', raise_exception=True)
def tpdocinfo_list(request):
    # กรองโปรเจคตามสิทธิ์ผู้ใช้
    if request.user.is_superuser:
        projects = Pjinfo.objects.filter(status='approved')
    else:
        projects = Pjinfo.objects.filter(status='approved', allowed_users=request.user)

    project_id = request.GET.get('project_id')
    tpdocs = TpdocInfo.objects.none()  # เริ่มต้นเป็น queryset ว่าง
    selected_project = None

    if project_id:
        try:
            if request.user.is_superuser:
                selected_project = projects.get(id=project_id)
            else:
                selected_project = projects.get(id=project_id, allowed_users=request.user)
            # กรอง TpdocInfo ตามโปรเจคที่เลือก (ผ่าน SpoolInfo)
            tpdocs = TpdocInfo.objects.filter(tpdoc_no__dwgno__pjno=selected_project).select_related('tpdoc_no', 'user')
        except Pjinfo.DoesNotExist:
            tpdocs = TpdocInfo.objects.none()
            selected_project = None

    # Pagination (ถ้าต้องการ)
    from django.core.paginator import Paginator
    paginator = Paginator(tpdocs, 8)  # แสดง 8 รายการต่อหน้า
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'projects': projects,
        'tpdocs': page_obj,
        'selected_project': project_id,
    }
    return render(request, 'ppms/tpdocinfo_list.html', context)
@login_required
@permission_required('ppms.can_add_tpdoc', raise_exception=True)
def tpdocinfo_create(request):
    if request.method == 'POST':
        form = TpdocInfoForm(request.POST, request.FILES, user=request.user)
        if form.is_valid():
            tpdoc = form.save(commit=False)
            tpdoc.created_by = request.user  # บันทึกผู้สร้างเอกสาร
            tpdoc.created_at = timezone.now()  # บันทึกวันที่สร้างเอกสาร
            tpdoc.user = request.user
            tpdoc.save()
            return redirect('tpdocinfo_list')
    else:
        form = TpdocInfoForm(user=request.user)  # ไม่มี instance
    return render(request, 'ppms/tpdocinfo_form.html', {'form': form})
@login_required
@permission_required('ppms.can_edit_tpdoc', raise_exception=True)
def tpdocinfo_update(request, pk):
    tpdoc = get_object_or_404(TpdocInfo, pk=pk)
    if request.method == 'POST':
        form = TpdocInfoForm(request.POST, request.FILES, instance=tpdoc)
        if form.is_valid():
            tpdoc = form.save(commit=False)
            tpdoc.updated_by = request.user  # บันทึกผู้แก้ไขเอกสาร
            tpdoc.updated_at = timezone.now()
            tpdoc.user = request.user
            tpdoc.save()
            return redirect('tpdocinfo_list')
    else:
        form = TpdocInfoForm(instance=tpdoc)
    return render(request, 'ppms/tpdocinfo_form.html', {'form': form})

@login_required
@permission_required('ppms.can_delete_tpdoc', raise_exception=True)
def tpdocinfo_delete(request, pk):
    tpdoc = get_object_or_404(TpdocInfo, pk=pk)
    if request.method == 'POST':
        tpdoc.delete()
        return redirect('tpdocinfo_list')
    return render(request, 'ppms/tpdocinfo_confirm_delete.html', {'tpdoc': tpdoc})

#===========================================================================================
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, permission_required
from django.core.paginator import Paginator
from django.db.models import OuterRef, Subquery
from .models import LcPriority, Pjinfo, Dwginfo

@login_required
@permission_required('ppms.can_view_lcpriority', raise_exception=True)
def lcpriority_list(request):
    if request.user.is_superuser:
        projects = Pjinfo.objects.filter(status='approved')
    else:
        projects = Pjinfo.objects.filter(status='approved', allowed_users=request.user)

    project_id = request.GET.get('project_id')
    search_dwgno = request.GET.get('search_dwgno', '').strip()
    search_lineclass = request.GET.get('search_lineclass', '').strip()

    drawings = Dwginfo.objects.all()
    if project_id:
        drawings = drawings.filter(pjno_id=project_id)
    if search_dwgno:
        drawings = drawings.filter(dwgno__icontains=search_dwgno)
    if search_lineclass:
        drawings = drawings.filter(lineclass__icontains=search_lineclass)

    # ดึงเฉพาะ lineclass ที่ไม่ซ้ำ
    drawings = drawings.values('lineclass').distinct().order_by('lineclass')

    # Annotate ข้อมูล Priority จาก LcPriority (join ด้วย lineclass string)
    from django.db.models import OuterRef, Subquery
    priority_subquery = LcPriority.objects.filter(lineclass__lineclass=OuterRef('lineclass')).order_by('-id')
    drawings = drawings.annotate(
        priority=Subquery(priority_subquery.values('priority')[:1]),
        created_by=Subquery(priority_subquery.values('created_by__username')[:1]),
        created_at=Subquery(priority_subquery.values('created_at')[:1]),
        lcpriority_id=Subquery(priority_subquery.values('id')[:1]),
    )

    paginator = Paginator(drawings, 8)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'projects': projects,
        'selected_project': project_id,
        'drawings': page_obj,
        'search_dwgno': search_dwgno,
        'search_lineclass': search_lineclass,
        'page_obj': page_obj,
    }
    return render(request, 'lcpriority_list.html', context)

@login_required
@permission_required('ppms.can_add_lcpriority', raise_exception=True)
def lcpriority_add(request):
    from .models import LcPriority, Dwginfo
    error = None
    if request.method == 'POST':
        lineclass_value = request.POST.get('lineclass')
        priority = request.POST.get('priority')
        dwginfo = Dwginfo.objects.filter(lineclass=lineclass_value).first()
        if dwginfo and priority:
            exists = LcPriority.objects.filter(lineclass=dwginfo, priority=priority).exists()
            if exists:
                error = "This Priority already exists for this Line Class."
            else:
                LcPriority.objects.create(
                    lineclass=dwginfo,
                    priority=priority,
                    created_by=request.user
                )
                return redirect('lcpriority_list')
    return render(request, 'lcpriority_add.html', {'error': error})

@login_required
@permission_required('ppms.can_view_lcpriority', raise_exception=True)
def lcpriority_detail(request, pk):
    priority = get_object_or_404(LcPriority, pk=pk)
    return render(request, 'lcpriority_detail.html', {'priority': priority})

@login_required
@permission_required('ppms.can_change_lcpriority', raise_exception=True)
def lcpriority_update_priority(request, pk):
    obj = get_object_or_404(LcPriority, pk=pk)
    if request.method == 'POST':
        obj.priority = request.POST.get('priority')
        obj.save()
    return redirect('lcpriority_list')


from django.views.decorators.http import require_POST
from django.contrib import messages
from .models import LcPriority

@login_required
@permission_required('ppms.can_delete_lcpriority', raise_exception=True)
@require_POST
def lcpriority_delete(request, pk):
    lcpriority = get_object_or_404(LcPriority, pk=pk)
    lcpriority.delete()
    messages.success(request, "Priority deleted successfully.")
    return redirect('lcpriority_list')


#============================================================================================


from django.core.paginator import Paginator
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib import messages
from .models import InspRequireDwg, Dwginfo, Pjinfo, Ndtmethod
from .forms import InspRequireDwgForm

@login_required
@permission_required('ppms.can_view_insprequir', raise_exception=True)
def insprequiredwg_list(request):
    if request.user.is_superuser:
        projects = Pjinfo.objects.filter(status='approved')
    else:
        projects = Pjinfo.objects.filter(status='approved', allowed_users=request.user)

    project_id = request.GET.get('project_id')
    dwgs = InspRequireDwg.objects.none()
    selected_project = None

    if project_id:
        if request.user.is_superuser:
            selected_project = get_object_or_404(Pjinfo, id=project_id, status='approved')
        else:
            selected_project = get_object_or_404(Pjinfo, id=project_id, status='approved', allowed_users=request.user)
        dwgs = InspRequireDwg.objects.filter(dwgno__pjno=selected_project)
    paginator = Paginator(dwgs, 8)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'ppms/insprequir_list.html', {
        'projects': projects,
        'insprequirs': page_obj,
        'selected_project': project_id,
        'page_obj': page_obj,
    })

@login_required
@permission_required('ppms.can_add_insprequir', raise_exception=True)
def insprequiredwg_create(request):
    project_id = request.GET.get('project_id')
    if not project_id:
        messages.error(request, 'Please select a project before adding an inspection requirement.')
        return redirect('insprequir_list')
    if request.user.is_superuser:
        selected_project = get_object_or_404(Pjinfo, id=project_id, status='approved')
    else:
        selected_project = get_object_or_404(Pjinfo, id=project_id, status='approved', allowed_users=request.user)
    if request.method == 'POST':
        form = InspRequireDwgForm(request.POST)
        if form.is_valid():
            inspectio_no = form.cleaned_data['inspectio_no']
            # ตรวจสอบซ้ำ
            if InspRequireDwg.objects.filter(inspectio_no=inspectio_no).exists():
                messages.error(request, f"InspRequireDwg with this Inspection No already exists.")
            else:
                obj = form.save(commit=False)
                obj.created_by = request.user
                obj.created_at = timezone.now()  # บันทึกวันที่สร้างเอกสาร
                obj.user = request.user
                obj.save()
                messages.success(request, 'Created successfully.')
                return redirect('insprequir_list')
    else:
        form = InspRequireDwgForm()
        form.fields['dwgno'].queryset = Dwginfo.objects.filter(pjno=selected_project)
        form.fields['ndt_method'].queryset = Ndtmethod.objects.all()
    return render(request, 'ppms/insprequir_form.html', {'form': form, 'selected_project': selected_project})

@login_required
@permission_required('ppms.can_edit_insprequir', raise_exception=True)
def insprequiredwg_update(request, pk):
    obj = get_object_or_404(InspRequireDwg, pk=pk)
    selected_project = obj.dwgno.pjno
    if request.method == 'POST':
        form = InspRequireDwgForm(request.POST, instance=obj)
        if form.is_valid():
            insprequiredwg = form.save(commit=False)
            insprequiredwg.updated_by = request.user
            insprequiredwg.updated_at = timezone.now()
            form.save()
            messages.success(request, 'Updated successfully.')
            return redirect('insprequir_list')
    else:
        form = InspRequireDwgForm(instance=obj)
        form.fields['dwgno'].queryset = Dwginfo.objects.filter(pjno=selected_project)
        form.fields['ndt_method'].queryset = Ndtmethod.objects.all()
    return render(request, 'ppms/insprequir_form.html', {'form': form, 'selected_project': selected_project})

@login_required
@permission_required('ppms.can_delete_insprequir', raise_exception=True)
def insprequiredwg_delete(request, pk):
    obj = get_object_or_404(InspRequireDwg, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, 'ลบข้อมูลสำเร็จ')
        return redirect('insprequir_list')
    return render(request, 'ppms/insprequir_confirm_delete.html', {'insprequir': obj})


#===========================================================================================

# ================= TpstsInfo CRUD Views =================
from .models import TpstsInfo, SpoolInfo
from django.db import models
from .forms import TpstsInfoForm
from spms.models import tpsts
from django.utils import timezone

# List View
from .models import Pjinfo

@login_required
@permission_required('ppms.can_view_tpstsinfo', raise_exception=True)
def tpstsinfo_list(request):
    # Get projects user can access (by user or group)
    from crms.models import Crinfo
    if request.user.is_superuser:
        projects = Pjinfo.objects.filter(status='approved')
        contractors = Crinfo.objects.all()
    else:
        projects = Pjinfo.objects.filter(status='approved').filter(
            models.Q(allowed_users=request.user) | models.Q(allowed_groups__in=request.user.groups.all())
        ).distinct()
        contractors = Crinfo.objects.filter(allowed_users=request.user)

    # Filter TpstsInfo by both project and contractor permissions
    tpstsinfos_qs = TpstsInfo.objects.filter(
        tpno__dwgno__pjno__in=projects,
        tpno__dwgno__ctr__in=contractors
    ).select_related('tpno', 'tpsts', 'tpno__dwgno', 'tpno__dwgno__ctr')

    # Filter by Test Pack No if searching
    search_tpno = request.GET.get('search_tpno', '').strip()
    if search_tpno:
        tpstsinfos_qs = tpstsinfos_qs.filter(tpno__tpno__icontains=search_tpno)

    # Pagination
    paginator = Paginator(tpstsinfos_qs, 8)
    page_number = request.GET.get('page') 
    page_obj = paginator.get_page(page_number) 

    # หา contractor (ctr) ที่เกี่ยวข้องกับข้อมูลใน tpstsinfos (เอาตัวแรกที่เจอ)
    contractor = None
    for obj in page_obj:
        ctr = getattr(obj.tpno.dwgno, 'ctr', None)
        if ctr:
            contractor = ctr
            break

    # Determine selected_project for display (auto-select if only one project)
    selected_project = None
    if projects.count() == 1:
        selected_project = projects.first()
    else:
        # Try to get from GET param if available
        project_id = request.GET.get('project_id')
        if project_id:
            try:
                selected_project = projects.get(id=project_id)
            except Pjinfo.DoesNotExist:
                selected_project = None

    return render(request, 'ppms/tpstsinfo_list.html', {
        'projects': projects,
        'tpstsinfos': page_obj,
        'page_obj': page_obj,
        'selected_project': selected_project,
        'contractor': contractor,
        'contractors': contractors,
        'user': request.user,
    })

# Create View
@login_required
@permission_required('ppms.can_add_tpstsinfo', raise_exception=True)
def tpstsinfo_create(request):
    if request.method == 'POST':
        form = TpstsInfoForm(request.POST, request.FILES, user=request.user)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.created_by = request.user
            obj.created_at = timezone.now()
            obj.user = request.user
            obj.save()
            messages.success(request, 'Test Pack Status created successfully.')
            return redirect('tpstsinfo_list')
    else:
        form = TpstsInfoForm(user=request.user)
    return render(request, 'ppms/tpstsinfo_form.html', {'form': form})

# Update View
@login_required
@permission_required('ppms.can_edit_tpstsinfo', raise_exception=True)
def tpstsinfo_update(request, pk):
    obj = get_object_or_404(TpstsInfo, pk=pk)
    if request.method == 'POST':
        form = TpstsInfoForm(request.POST, instance=obj, user=request.user)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.updated_by = request.user
            obj.updated_at = timezone.now()
            obj.save()
            messages.success(request, 'Test Pack Status updated successfully.')
            return redirect('tpstsinfo_list')
    else:
        form = TpstsInfoForm(instance=obj, user=request.user)
    return render(request, 'ppms/tpstsinfo_form.html', {'form': form, 'object': obj})

# Delete View
@login_required
@permission_required('ppms.can_delete_tpstsinfo', raise_exception=True)
def tpstsinfo_delete(request, pk):
    obj = get_object_or_404(TpstsInfo, pk=pk)
    if request.method == 'POST':
        obj.delete()
        messages.success(request, 'Test Pack Status deleted successfully.')
        return redirect('tpstsinfo_list')
    return render(request, 'ppms/tpstsinfo_confirm_delete.html', {'object': obj})


from django.http import JsonResponse
from .models import SpoolInfo, Pjinfo  # หรือโมเดลที่ tpno ชี้ไป

@login_required
def get_project_by_tpno(request):
    tpno_id = request.GET.get('tpno_id')
    data = {'pjno': '', 'pjname': ''}
    if tpno_id:
        try:
            spool = SpoolInfo.objects.select_related('pjno').get(id=tpno_id)
            if spool.pjno:
                data['pjno'] = spool.pjno.pjno
                data['pjname'] = spool.pjno.pjname
        except SpoolInfo.DoesNotExist:
            pass
    return JsonResponse(data)
# ================= TpstsInfo CRUD Views =================================================

#===========================================================================================
from django.shortcuts import render, redirect
from django.utils import timezone
from datetime import datetime
from .models import JcaInfo, SpoolInfo

def jcainfo_single_page(request):
    jcainfos = JcaInfo.objects.exclude(jca_sts='Cancelled').order_by('-jca_date')
    spoolinfos = SpoolInfo.objects.select_related('dwgno').all().order_by('dwgno__dwgno', 'spoolno')

    saved_spool_id = None  # ✅ ป้องกัน error กรณี GET

    if request.method == 'POST':
        # ✅ กรณีบันทึก JCA ใหม่หรือแก้ไข
        if 'save_spool' in request.POST:
            spool_id = request.POST.get('save_spool')
            saved_spool_id = int(spool_id)
            try:
                spool = SpoolInfo.objects.get(id=spool_id)
                jca_date_str = request.POST.get(f'jca_date_{spool_id}')
                jca_sts = "Approved"  # ✅ บังคับให้เป็น Approved เสมอ

                # ตรวจสอบและแปลงวันที่
                if jca_date_str:
                    jca_date = datetime.strptime(jca_date_str, '%Y-%m-%d').date()
                else:
                    jca_date = timezone.now().date()

                # สร้างหรืออัปเดต JCA
                jcainfo, created = JcaInfo.objects.get_or_create(
                    dwgno=spool.dwgno,
                    spoolno=spool,
                    jca_date=jca_date,
                    defaults={
                        'jca_sts': jca_sts,
                        'created_by': request.user,
                        'updated_by': request.user,
                    }
                )
                if not created:
                    jcainfo.jca_sts = jca_sts
                    jcainfo.updated_by = request.user
                    jcainfo.save()

            except SpoolInfo.DoesNotExist:
                pass

        # ✅ กรณียกเลิก JCA
        elif 'cancel_jca' in request.POST:
            jca_id = request.POST.get('cancel_jca')
            try:
                jcainfo = JcaInfo.objects.get(id=jca_id)
                jcainfo.jca_sts = 'Cancelled'
                jcainfo.updated_by = request.user
                jcainfo.save()
            except JcaInfo.DoesNotExist:
                pass

        return redirect('jcainfo_page')  # ✅ redirect หลัง POST เสร็จ

    context = {
        'jcainfos': jcainfos,
        'spoolinfos': spoolinfos,
        'today': timezone.now().date(),
        'saved_spool_id': saved_spool_id,
    }
    return render(request, 'ppms/jcainfo_page.html', context)


#============================================================================================
# PPMS - Inspection Request (insrqinfo) Views
#============================================================================================

from django.core.paginator import Paginator
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib import messages
from .models import insrqinfo, Dwginfo, Pjinfo
from .forms import InsrqinfoForm
from django.http import JsonResponse
from django.utils import timezone
from django.urls import reverse

@login_required
@permission_required('ppms.can_view_insrqinfo', raise_exception=True)
def insrqinfo_list(request):
    from crms.models import Crinfo

    # Filter projects and contractors by user permission
    if request.user.is_superuser or request.user.is_staff:
        projects = Pjinfo.objects.filter(status='approved')
        contractors = Crinfo.objects.all()
        insrqinfos = insrqinfo.objects.all()
    else:
        projects = Pjinfo.objects.filter(status='approved', allowed_users=request.user)
        contractors = Crinfo.objects.filter(allowed_users=request.user)
        # User เห็นเฉพาะรายการที่ตัวเองสร้าง
        insrqinfos = insrqinfo.objects.filter(
            lineclass__pjno__in=projects,
            lineclass__ctr__in=contractors,
            created_by=request.user
        )

    # Contractor filter (GET param: contractor)
    contractor_id = request.GET.get('contractor')
    selected_contractor = None
    if contractor_id:
        if request.user.is_superuser or request.user.is_staff:
            selected_contractor = Crinfo.objects.filter(id=contractor_id).first()
        else:
            selected_contractor = Crinfo.objects.filter(id=contractor_id, allowed_users=request.user).first()
        if selected_contractor:
            insrqinfos = insrqinfos.filter(lineclass__ctr=selected_contractor)

    selected_project = None

    # Pagination: 8 items per page
    paginator = Paginator(insrqinfos.order_by('-id'), 8)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    unique_contractors = []
    seen = set()
    for ins in insrqinfos:
        ctr = getattr(ins.lineclass, 'ctr', None)
        if ctr and ctr.id not in seen:
            unique_contractors.append(ctr)
            seen.add(ctr.id)

    # ...ใน context เพิ่ม...
    context = {
        'projects': projects,
        'contractors': contractors,
        'selected_contractor': selected_contractor,
        'show_contractor': contractors.count() > 1,
        'insrqinfos': page_obj,
        'selected_project': selected_project,
        'page_obj': page_obj,
        'unique_contractors': unique_contractors,  # <<--- เพิ่มบรรทัดนี้
    }
    return render(request, 'ppms/insrqinfo_list.html', context)

@login_required
@permission_required('ppms.can_add_insrqinfo', raise_exception=True)
def insrqinfo_create(request):
    from crms.models import Crinfo 

    project_id = request.GET.get('project_id')

    # Superuser: select project first if not provided
    if request.user.is_superuser and not project_id:
        projects = Pjinfo.objects.filter(status='approved')
        if request.method == 'POST':
            project_id = request.POST.get('project_id')
            if not project_id:
                messages.error(request, 'Please select a project before adding an inspection.')
            else:
                return redirect(f"{reverse('insrqinfo_create')}?project_id={project_id}")
        return render(request, 'ppms/insrqinfo_select_project.html', {'projects': projects})

    # Normal user: must have project_id
    if not project_id:
        messages.error(request, 'Please select a project before adding an inspection.')
        return redirect('insrqinfo_list')

    # Get project and check permission
    try:
        if request.user.is_superuser:
            selected_project = Pjinfo.objects.get(id=project_id, status='approved')
        else:
            selected_project = Pjinfo.objects.get(id=project_id, status='approved', allowed_users=request.user)
    except Pjinfo.DoesNotExist:
        messages.error(request, 'The selected project does not exist or you do not have permission.')
        return redirect('insrqinfo_list')

    # Filter contractors for this project and user
    if request.user.is_superuser or request.user.is_staff:
        contractors = Crinfo.objects.filter(dwginfo__pjno=selected_project).distinct()
    else:
        contractors = Crinfo.objects.filter(
            dwginfo__pjno=selected_project,
            allowed_users=request.user
        ).distinct()

    # Contractor selection logic
    selected_contractor_id = request.POST.get('contractor_id') if request.method == 'POST' else request.GET.get('contractor_id')
    if contractors.count() == 1:
        selected_contractor = contractors.first()
    else:
        selected_contractor = contractors.filter(id=selected_contractor_id).first() if selected_contractor_id else None

    # Filter Dwginfo (lineclass) for allowed project and selected contractor only
    allowed_dwginfo = Dwginfo.objects.none()
    allowed_lineclasses = []
    if selected_contractor:
        allowed_dwginfo = Dwginfo.objects.filter(
            pjno=selected_project,
            ctr=selected_contractor
        ).distinct()
        allowed_lineclasses = allowed_dwginfo.values_list('lineclass', flat=True).distinct()

    if request.method == 'POST' and project_id:
        form = InsrqinfoForm(
            request.POST, request.FILES,
            allowed_lineclasses=allowed_lineclasses,
            selected_project=selected_project,
            selected_contractor=selected_contractor
        )
        if form.is_valid():
            insrqinfo_instance = form.save(commit=False)
            insrqinfo_instance.created_by = request.user
            insrqinfo_instance.created_at = timezone.now()
            insrqinfo_instance.save()
            messages.success(request, 'Inspection Request created successfully.')
            return redirect('insrqinfo_list')
    else:
        form = InsrqinfoForm(
            allowed_lineclasses=allowed_lineclasses,
            selected_project=selected_project,
            selected_contractor=selected_contractor
        )

    return render(request, 'ppms/insrqinfo_form.html', {
        'form': form,
        'selected_project': selected_project,
        'contractors': contractors,
        'selected_contractor': selected_contractor,
        'require_contractor_select': contractors.count() > 1,
    })

@login_required
@permission_required('ppms.can_edit_insrqinfo', raise_exception=True)
def insrqinfo_update(request, pk):
    insrqinfo_instance = get_object_or_404(insrqinfo, pk=pk)
    
    # ตรวจสอบสิทธิ์การแก้ไข - เฉพาะผู้สร้างหรือ superuser เท่านั้น
    if not request.user.is_superuser and insrqinfo_instance.created_by != request.user:
        messages.error(request, 'You do not have permission to edit this inspection request.')
        return redirect('insrqinfo_list')
    
    selected_project = insrqinfo_instance.lineclass.pjno  # ดึงโปรเจ็กต์ที่สัมพันธ์กับ lineclass

    if request.method == 'POST':
        form = InsrqinfoForm(request.POST, request.FILES, instance=insrqinfo_instance)
        if form.is_valid():
            insrqinfo_instance = form.save(commit=False)
            insrqinfo_instance.updated_by = request.user  # บันทึกผู้แก้ไข
            insrqinfo_instance.updated_at = timezone.now()  # บันทึกวันที่แก้ไข
            insrqinfo_instance.save()
            messages.success(request, 'Inspection Request updated successfully.')
            return redirect('insrqinfo_list')
    else: 
        form = InsrqinfoForm(instance=insrqinfo_instance)
        # กรอง lineclass ตามโปรเจ็กต์ที่สัมพันธ์กับ insrqinfo
        form.fields['lineclass'].queryset = Dwginfo.objects.filter(pjno=selected_project)

    return render(request, 'ppms/insrqinfo_form.html', {'form': form, 'selected_project': selected_project})

@login_required
@permission_required('ppms.can_delete_insrqinfo', raise_exception=True)
def insrqinfo_delete(request, pk):
    insrqinfo_instance = get_object_or_404(insrqinfo, pk=pk)
    
    # ตรวจสอบสิทธิ์การลบ - เฉพาะผู้สร้างหรือ superuser เท่านั้น
    if not request.user.is_superuser and insrqinfo_instance.created_by != request.user:
        messages.error(request, 'You do not have permission to delete this inspection request.')
        return redirect('insrqinfo_list')
        
    if request.method == 'POST':
        insrqinfo_instance.delete()
        messages.success(request, 'Inspection Request deleted successfully.')
        return redirect('insrqinfo_list')
    return render(request, 'ppms/insrqinfo_confirm_delete.html', {'insrqinfo': insrqinfo_instance})

@login_required
def get_lineclass_by_project(request):
    project_id = request.GET.get('project_id')
    if project_id:
        # ตรวจสอบสิทธิ์ก่อนแสดงข้อมูล
        if not request.user.is_superuser:
            # ผู้ใช้ทั่วไปเห็นเฉพาะ lineclass ในโปรเจกต์ที่มีสิทธิ์
            try:
                project = Pjinfo.objects.get(id=project_id, allowed_users=request.user)
            except Pjinfo.DoesNotExist:
                return JsonResponse({'error': 'Permission denied'}, status=403)
        
        lineclasses = Dwginfo.objects.filter(pjno_id=project_id).values('id', 'lineclass')
        data = [{'id': lc['id'], 'lineclass': lc['lineclass']} for lc in lineclasses]
        return JsonResponse(data, safe=False)
    return JsonResponse({'error': 'Invalid project_id'}, status=400)

# File download view with proper content type detection
@login_required
def insrqinfo_download_file(request, pk):
    """
    Download attached file with proper content type and security checks
    """
    insrqinfo_instance = get_object_or_404(insrqinfo, pk=pk)
    
    # ตรวจสอบสิทธิ์การเข้าถึงไฟล์
    if not request.user.is_superuser and insrqinfo_instance.created_by != request.user:
        messages.error(request, 'You do not have permission to access this file.')
        return redirect('insrqinfo_list')
    
    if not insrqinfo_instance.insp_atta or not insrqinfo_instance.insp_atta.name:
        messages.error(request, 'No file attached to this inspection request.')
        return redirect('insrqinfo_list')
    
    try:
        import mimetypes
        import os
        from django.http import FileResponse
        from django.conf import settings
        
        # Get the file path
        file_path = insrqinfo_instance.insp_atta.path
        
        if not os.path.exists(file_path):
            messages.error(request, 'File not found on server.')
            return redirect('insrqinfo_list')
        
        # Detect content type
        content_type, encoding = mimetypes.guess_type(file_path)
        if content_type is None:
            content_type = 'application/octet-stream'
        
        # Open and return file
        response = FileResponse(
            open(file_path, 'rb'),
            content_type=content_type,
            as_attachment=True,
            filename=os.path.basename(file_path)
        )
        
        return response
        
    except Exception as e:
        messages.error(request, f'Error downloading file: {str(e)}')
        return redirect('insrqinfo_list')

#============================================================================================
