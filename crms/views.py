from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Crinfo
from .forms import CrinfoForm
from django.contrib.auth.decorators import permission_required
from django.core.paginator import Paginator
from django.contrib.auth.models import User
from django.utils import timezone
from pjms.models import Pjinfo

 
from django.contrib.auth.models import Group

from django.db.models import Q

@login_required
@permission_required('crms.can_view_crinfo', raise_exception=True)
def crinfo_list(request):
    user = request.user
    if user.is_superuser:
        crinfos = Crinfo.objects.all()
    else:
        # ดึงโปรเจคที่ user มีสิทธิ์
        allowed_projects = Pjinfo.objects.filter(
            Q(allowed_users=user) | Q(allowed_groups__in=user.groups.all())
        ).distinct()
        # แสดงเฉพาะ CR ที่อยู่ในโปรเจคที่ user มีสิทธิ์
        crinfos = Crinfo.objects.filter(
            Q(pjno__in=allowed_projects)
        ).distinct()
    return render(request, 'crms/crinfo_list.html', {'crinfos': crinfos})

# เพิ่มข้อมูล (Create)
@login_required 
@permission_required('crms.can_add_crinfo', raise_exception=True)
def crinfo_create(request):
    if request.method == 'POST':
        form = CrinfoForm(request.POST, user=request.user)
        if form.is_valid():
            crinfo = form.save(commit=False)
            crinfo.created_by = request.user
            crinfo.created_at = timezone.now()
            form.save()
            return redirect('crinfo_list')
    else:
        form = CrinfoForm(user=request.user)
    return render(request, 'crms/crinfo_form.html', {'form': form})

# แก้ไขข้อมูล (Update)
@login_required
@permission_required('crms.can_edit_crinfo', raise_exception=True)
def crinfo_update(request, pk):
    crinfo = get_object_or_404(Crinfo, pk=pk)

    if crinfo.cr_status == 'approved' and not request.user.is_superuser:
        return render(request, 'crms/error.html', {
            'message': "You do not have permission to edit an approved CR."
        })

    if request.method == 'POST':
        form = CrinfoForm(request.POST, instance=crinfo, user=request.user)
        if form.is_valid():
            crinfo = form.save(commit=False)
            crinfo.updated_by = request.user
            crinfo.updated_at = timezone.now()
            form.save()
            return redirect('crinfo_list')
    else:
        form = CrinfoForm(instance=crinfo, user=request.user)
    return render(request, 'crms/crinfo_form.html', {'form': form})


# ลบข้อมูล (Delete)
# ลบข้อมูล (Delete)
@login_required
@permission_required('crms.can_delete_crinfo', raise_exception=True)
def crinfo_delete(request, pk):
    crinfo = get_object_or_404(Crinfo, pk=pk)

    # ตรวจสอบสถานะและสิทธิ์
    if crinfo.cr_status == 'approved' and not request.user.is_superuser:
        # หากสถานะเป็น approved และไม่ใช่ superuser ให้แสดงข้อผิดพลาด
        return render(request, 'crms/error.html', {
            'message': "You do not have permission to delete an approved CR."
        })

    if request.method == 'POST':
        crinfo.delete()
        return redirect('crinfo_list')

    return render(request, 'crms/crinfo_confirm_delete.html', {'crinfo': crinfo})


#




from django.contrib.auth.decorators import permission_required

# อนุมัติข้อมูล (Approve)
@login_required
@permission_required('crms.can_approve_crinfo', raise_exception=True)
def crinfo_approve(request, pk):
    crinfo = get_object_or_404(Crinfo, pk=pk)
    if crinfo.cr_status == 'pending':  # อนุญาตเฉพาะสถานะ 'pending'
        crinfo.cr_status = 'approved'
        crinfo.approved_by = request.user
        crinfo.approved_at = timezone.now()
        crinfo.save()
    return redirect('crinfo_list')


#=============================================================================================
 

