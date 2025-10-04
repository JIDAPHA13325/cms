from django.core.mail import send_mail
from django.contrib.auth.models import User
from django.shortcuts import render, redirect
from .models import Pjinfo
from .forms import PjinfoForm
from django.contrib.auth.decorators import login_required, permission_required
from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator
from django.utils import timezone




# แสดงรายการข้อมูล (Read)
@login_required
@permission_required('pjms.can_view_pjinfo', raise_exception=True)
def pjinfo_list(request):
    if request.user.is_superuser:
        # หากเป็น superuser ให้แสดงทุก Project
        projects = Pjinfo.objects.all()
    else:
        # กรองเฉพาะ Projects ที่ผู้ใช้ได้รับอนุญาต
        projects = Pjinfo.objects.filter(allowed_users=request.user)

    paginator = Paginator(projects, 10)  # แบ่งข้อมูลเป็นหน้าละ 5 แถว
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'pjms/pjinfo_list.html', {'projects': page_obj})

# เพิ่มข้อมูล (Create)
@login_required
@permission_required('pjms.can_add_pjinfo', raise_exception=True)
def pjinfo_create(request):
    if request.method == 'POST':
        form = PjinfoForm(request.POST)
        if form.is_valid():
            project = form.save(commit=False)
            project.status = 'pending'  # ตั้งสถานะเป็น pending
            project.created_by = request.user 
            project.updated_by = request.user
            project.save()

            # ส่งอีเมลแจ้งเตือน
            notify_approvers(project)

            return redirect('pjinfo_list')
    else:
        form = PjinfoForm()
    return render(request, 'pjms/pjinfo_form.html', {'form': form})

def notify_approvers(project):
    # ดึงผู้ใช้งานที่มีสิทธิ์ approve
    approvers = User.objects.filter(groups__name='Approvers')  # สมมติว่ากลุ่ม Approvers มีสิทธิ์ approve
    approver_emails = [user.email for user in approvers if user.email]

    # ส่งอีเมลแจ้งเตือน
    if approver_emails:
        send_mail(
            subject=f'New Project Pending Approval: {project.pjname}',
            message=f'A new project "{project.pjname}" is pending approval. Please review it.',
            from_email='noreply@example.com',  # เปลี่ยนเป็นอีเมลของระบบ
            recipient_list=approver_emails,
            fail_silently=False,
        )

# แก้ไขข้อมูล (Update)
@login_required
@permission_required('pjms.can_edit_pjinfo', raise_exception=True)
def pjinfo_update(request, pk):
    project = get_object_or_404(Pjinfo, pk=pk)
    if request.method == 'POST':
        form = PjinfoForm(request.POST, instance=project)
        if form.is_valid():
            project = form.save(commit=False)
            project.updated_by = request.user
            form.save()
            return redirect('pjinfo_list')
    else:
        form = PjinfoForm(instance=project)
    return render(request, 'pjms/pjinfo_form.html', {'form': form})


# ลบข้อมูล (Delete)
@login_required
@permission_required('pjms.can_delete_pjinfo', raise_exception=True)
def pjinfo_delete(request, pk):
    project = get_object_or_404(Pjinfo, pk=pk)
    if request.method == 'POST':
        project.delete()
        return redirect('pjinfo_list')
    return render(request, 'pjms/pjinfo_confirm_delete.html', {'project': project})



@permission_required('pjms.can_approve_project', raise_exception=True)
def approve_project(request, pk):
    project = get_object_or_404(Pjinfo, pk=pk)
    if project.status == 'pending':  # อนุญาตเฉพาะสถานะ 'pending'
        project.status = 'approved'
        project.approved_by = request.user
        project.approved_at = timezone.now()
        project.save()
    return redirect('pjinfo_list')


#===================================================================================
 