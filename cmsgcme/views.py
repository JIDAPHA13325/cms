from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from ppms.models import Pjinfo, Dwginfo, FitupInfo, WeldInfo, Ndtinfo, NdtRepinfo, JointInfo, TpstsInfo, SpoolInfo
from spms.models import tpsts
from django.db.models import Sum, Count, Q
from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404
from ppms.models import Pjinfo

@login_required
def dashboard(request): 
    user = request.user
    # กรองเฉพาะโปรเจคที่ user มีสิทธิ์
    if user.is_superuser:
        projects = Pjinfo.objects.filter(status='approved')
    else:
        projects = Pjinfo.objects.filter(status='approved', allowed_users=user)

    selected_project_id = request.GET.get('project_id')
    selected_dwgno = request.GET.get('dwgno')
    selected_project = None
    
    # ตรวจสอบว่า project_id ที่เลือกอยู่ใน projects ที่ user มีสิทธิ์เท่านั้น
    if selected_project_id:
        try:
            selected_project = projects.get(id=selected_project_id)
        except Pjinfo.DoesNotExist:
            selected_project = None
    dashboard_data = {}
    dwgno_summary = []
    spoolno_summary = []
    # ====== New: Total Approved Welds Summary ======
    total_approved_joint_count = 0
    total_approved_joint_size = 0
    # กำหนดค่า default สำหรับ dwgno_totals
    dwgno_totals = {
        'remaining': 0,
        'total_db_shop': 0, 
        'total_db_field': 0, 
    }
    # กำหนดค่า default สำหรับตัวแปร context
    total_db = 0
    total_db_shop = 0
    total_db_field = 0
    remaining_db_shop = 0
    remaining_db_field = 0
    remaining_db_all = 0

    # ================== Test Pack Status Dashboard =====================
    tpsts_percent = []
    tpsts_total = 0
    tpsts_statuses = tpsts.objects.all()
    if selected_project:
        # Calculate total approved joints and size only after selected_project is set
        # Filter by date if provided
        from datetime import datetime
        start_date = request.GET.get('start_date')
        finish_date = request.GET.get('finish_date')
        
        # เพิ่มการกรอง JRP ออกจากการคำนวณ
        base_filter = Q(jointno__dwgno__pjno=selected_project) & ~Q(jointno__jt_category__jtcategory='JRP')
        
        weldinfo_filter = {
            'weld_sts': 'approved',
            'welding_date__isnull': False,
        }
        
        weldinfo_qs = WeldInfo.objects.filter(base_filter, **weldinfo_filter)
        
        if start_date:
            try:
                start_obj = datetime.strptime(start_date, '%Y-%m-%d').date()
                weldinfo_qs = weldinfo_qs.filter(welding_date__gte=start_obj)
            except Exception:
                pass
        if finish_date: 
            try:
                finish_obj = datetime.strptime(finish_date, '%Y-%m-%d').date()
                weldinfo_qs = weldinfo_qs.filter(welding_date__lte=finish_obj)
            except Exception:
                pass
                
        total_approved_joint_count = weldinfo_qs.count()
        total_approved_joint_size = weldinfo_qs.aggregate(sum_size=Sum('jointno__size'))['sum_size'] or 0

        # กรอง JRP ออกจาก JointInfo calculations
        jointinfo_base = JointInfo.objects.filter(dwgno__pjno=selected_project).exclude(jt_category__jtcategory='JRP')
        
        jointinfo_data = jointinfo_base.aggregate(
            total_jointno=Count('id'),
            total_di=Sum('size')
        )

        fitup_di = (
            FitupInfo.objects.filter(
                jointno__dwgno__pjno=selected_project, 
                fitup_sts='approved'
            ).exclude(jointno__jt_category__jtcategory='JRP')
            .aggregate(total_di=Sum('jointno__size'))['total_di'] or 0
        )
        
        welding_di = (
            WeldInfo.objects.filter(
                jointno__dwgno__pjno=selected_project, 
                weld_sts='approved'
            ).exclude(jointno__jt_category__jtcategory='JRP')
            .aggregate(total_di=Sum('jointno__size'))['total_di'] or 0
        )

        total_fitup = FitupInfo.objects.filter(
            jointno__dwgno__pjno=selected_project, 
            fitup_sts='approved'
        ).exclude(jointno__jt_category__jtcategory='JRP').count()
        
        total_welding = WeldInfo.objects.filter(
            jointno__dwgno__pjno=selected_project, 
            weld_sts='approved'
        ).exclude(jointno__jt_category__jtcategory='JRP').count()
        
        # รวม size ทั้งหมด (ไม่รวม JRP)
        total_db = jointinfo_base.aggregate(sum_size=Sum('size'))['sum_size'] or 0
        
        # รวม size เฉพาะ SHOP (ไม่รวม JRP)
        total_db_shop = (
            JointInfo.objects.filter(dwgno__pjno=selected_project, weld_location='SHOP')
            .exclude(jt_category__jtcategory='JRP')
            .aggregate(sum_size=Sum('size'))['sum_size'] or 0
        )
        
        # รวม size เฉพาะ FIELD (ไม่รวม JRP)
        total_db_field = (
            JointInfo.objects.filter(dwgno__pjno=selected_project, weld_location='FIELD')
            .exclude(jt_category__jtcategory='JRP')
            .aggregate(sum_size=Sum('size'))['sum_size'] or 0
        )

        # รวม size ที่ weldinfo approved เฉพาะ SHOP (ไม่รวม JRP)
        welded_db_shop = (
            WeldInfo.objects.filter(
                jointno__dwgno__pjno=selected_project,
                jointno__weld_location='SHOP',
                weld_sts='approved'
            ).exclude(jointno__jt_category__jtcategory='JRP')
            .aggregate(sum_size=Sum('jointno__size'))['sum_size'] or 0
        )

        # รวม size ที่ weldinfo approved เฉพาะ FIELD (ไม่รวม JRP)
        welded_db_field = (
            WeldInfo.objects.filter(
                jointno__dwgno__pjno=selected_project,
                jointno__weld_location='FIELD',
                weld_sts='approved'
            ).exclude(jointno__jt_category__jtcategory='JRP')
            .aggregate(sum_size=Sum('jointno__size'))['sum_size'] or 0
        )

        # คำนวณ remaining (ensure all are int, not None)
        remaining_db_shop = (total_db_shop or 0) - (welded_db_shop or 0)
        remaining_db_field = (total_db_field or 0) - (welded_db_field or 0)
        remaining_db_all = remaining_db_shop + remaining_db_field

        dashboard_data = {
            'total_jointno': jointinfo_data['total_jointno'] or 0,
            'total_di': jointinfo_data['total_di'] or 0,
            'total_fitup': total_fitup,
            'total_welding': total_welding,
            'fitup_di': fitup_di,
            'welding_di': welding_di,
        }

        # DWG No Summary (ไม่รวม JRP)
        dwgno_summary = (
            JointInfo.objects.filter(dwgno__pjno=selected_project)
            .exclude(jt_category__jtcategory='JRP')
            .values('dwgno__dwgno')
            .annotate(
                total_jointno=Count('id'),
                total_db_shop=Sum('size', filter=Q(weld_location='SHOP')),
                total_db_field=Sum('size', filter=Q(weld_location='FIELD')),
            )
            .order_by('dwgno__dwgno')
        )

        for item in dwgno_summary:
            dwgno_totals['total_db_shop'] += item.get('total_db_shop') or 0
            dwgno_totals['total_db_field'] += item.get('total_db_field') or 0
        spoolno_filter = Q(dwgno__pjno=selected_project) & ~Q(jt_category__jtcategory='JRP')
        if selected_dwgno:
            spoolno_filter &= Q(dwgno__dwgno=selected_dwgno)
        spoolno_summary = (
            JointInfo.objects.filter(spoolno_filter)
            .values('spoolno__spoolno')
            .annotate(
                total_jointno=Count('id'),
                total_fitup=Count('id', filter=Q(fitupinfo_jointno__fitup_sts='approved')),
                total_welding=Count('id', filter=Q(weldinfo__weld_sts='approved'))
            )
            .order_by('spoolno__spoolno')
        )
        # แปลง queryset เป็น list เพื่อเพิ่ม field ใหม่
        spoolno_summary = list(spoolno_summary)
        for item in spoolno_summary:
            total_jointno = item['total_jointno'] or 0
            item['fitup_percent'] = round(item['total_fitup'] / total_jointno * 100, 2) if total_jointno else 0
            item['welding_percent'] = round(item['total_welding'] / total_jointno * 100, 2) if total_jointno else 0
            

        # Test Pack Status Summary (ไม่รวม JRP)
        tp_total = (
            TpstsInfo.objects.filter(tpno__dwgno__pjno=selected_project)
            .exclude(tpno__dwgno__jointinfo__jt_category__jtcategory='JRP')
            .distinct().count()
        )
        tpsts_total = tp_total
        for status in tpsts_statuses:
            count = (
                TpstsInfo.objects.filter(tpno__dwgno__pjno=selected_project, tpsts=status)
                .exclude(tpno__dwgno__jointinfo__jt_category__jtcategory='JRP')
                .distinct().count()
            )
            percent = round((count / tp_total * 100), 2) if tp_total else 0
            tpsts_percent.append({
                'tpsts': status.tpsts,
                'description': status.description,
                'weigth': status.weigth,
                'count': count,
                'percent': percent,
            })
    # ================== Test Pack Status Dashboard (by Test Package No, filter by contractor) =====================
    # --- Test Package Document Status (with contractor filter) ---   
    tp_package_summary = []
    contractors = []
    selected_contractor = request.GET.get('contractor', '')
    tp_package_summary_all = []  # For Welding Summary by Test Package (no contractor filter)
    if selected_project:
        # Get all unique contractors for dropdown (use tpno__dwgno__ctr which is ForeignKey to Crinfo) (ไม่รวม JRP)
        contractors = (
            TpstsInfo.objects.filter(tpno__dwgno__pjno=selected_project)
            .exclude(tpno__dwgno__jointinfo__jt_category__jtcategory='JRP')
            .values('tpno__dwgno__ctr', 'tpno__dwgno__ctr__sub_con_name')
            .distinct().order_by('tpno__dwgno__ctr__sub_con_name')
        )
        contractors = [c for c in contractors if c['tpno__dwgno__ctr']]  # remove None
        # Filter only for selected contractor if provided (for Test Package Document Status only)
        tp_filter = {'tpno__dwgno__pjno': selected_project}
        if selected_contractor:
            tp_filter['tpno__dwgno__ctr'] = selected_contractor
        tp_packages = (
            TpstsInfo.objects.filter(**tp_filter)
            .exclude(tpno__dwgno__jointinfo__jt_category__jtcategory='JRP')
            .values('tpno__tpno').distinct()
        )
        for pkg in tp_packages:
            tpno = pkg['tpno__tpno']
            status_counts = (
                TpstsInfo.objects.filter(tpno__tpno=tpno, **tp_filter)
                .exclude(tpno__dwgno__jointinfo__jt_category__jtcategory='JRP')
                .values('tpsts__tpsts', 'tpsts__weigth')
                .annotate(count=Count('id')).order_by('tpsts__tpsts')
            )
            total = sum([s['count'] for s in status_counts])
            status_list = []
            sum_weight = 0
            for s in status_counts:
                weight = s.get('tpsts__weigth') or 0
                percent = (weight * s['count'])
                sum_weight += percent
                status_list.append({
                    'status': s['tpsts__tpsts'],
                    'count': s['count'],
                    'weight': weight,
                    'percent': percent,
                })
            # Joint count (all joints in this TP)
            joint_count = JointInfo.objects.filter(spoolno__tpno=tpno).count()
            # Approved joint size sum (welding approved only)
            approved_joint_count = WeldInfo.objects.filter(jointno__spoolno__tpno=tpno, weld_sts='approved').aggregate(sum_size=Sum('jointno__size'))['sum_size'] or 0
            # All DB size (sum size of all joints in this TP)
            all_db_size = JointInfo.objects.filter(spoolno__tpno=tpno).aggregate(db_size=Sum('size'))['db_size'] or 0
            # Calculate remain_db (handle None as 0)
            remain_db = (all_db_size or 0) - (approved_joint_count or 0)
            tp_package_summary.append({
                'tpno': tpno,
                'statuses': status_list,
                'total': total,  # for TP Status table
                'joint_count': joint_count,  # for Welding Summary by Test Package (all joints)
                'approved_joint_count': approved_joint_count,  # for Welding Summary by Test Package (approved only)
                'db_size': all_db_size,  # for Welding Summary by Test Package (all joints, not just approved)
                'remain_db': remain_db,  # for Remain DB column
                'sum_weight': sum_weight,
            })
        # --- For Welding Summary by Test Package (NO contractor filter, always all) --- (ไม่รวม JRP)
        tpnos = (
            SpoolInfo.objects.filter(dwgno__pjno=selected_project)
            .exclude(dwgno__jointinfo__jt_category__jtcategory='JRP')
            .values_list('tpno', flat=True)
            .distinct()
        )
        tp_package_summary_all = []
        for tpno in tpnos:
            if not tpno:
                continue
            joint_count = JointInfo.objects.filter(spoolno__tpno=tpno).count()
            approved_joint_count = WeldInfo.objects.filter(jointno__spoolno__tpno=tpno, weld_sts='approved').aggregate(sum_size=Sum('jointno__size'))['sum_size'] or 0
            all_db_size = JointInfo.objects.filter(spoolno__tpno=tpno).aggregate(db_size=Sum('size'))['db_size'] or 0
            remain_db = (all_db_size or 0) - (approved_joint_count or 0)
            tp_package_summary_all.append({
                'tpno': tpno,
                'joint_count': joint_count,
                'approved_joint_count': approved_joint_count,
                'db_size': all_db_size,
                'remain_db': remain_db,
            })
            

    # ================== Welding Summary by Date (Approved Welds Only) =====================
    from django.db.models.functions import TruncDate
    from datetime import datetime
    start_date = request.GET.get('start_date')
    finish_date = request.GET.get('finish_date')
    weldinfo_by_date = []
    weldinfo_by_date_error = None
    try:
        weldinfo_qs = WeldInfo.objects.filter(
            jointno__dwgno__pjno=selected_project,
            weld_sts='approved',
            weld_date__isnull=False
        )
        if start_date:
            try:
                start_obj = datetime.strptime(start_date, '%Y-%m-%d').date()
                weldinfo_qs = weldinfo_qs.filter(weld_date__gte=start_obj)
            except Exception:
                pass
        if finish_date:
            try:
                finish_obj = datetime.strptime(finish_date, '%Y-%m-%d').date()
                weldinfo_qs = weldinfo_qs.filter(weld_date__lte=finish_obj)
            except Exception:
                pass
        # DEBUG: print จำนวน record ที่ query ได้
        # print("WeldInfo count:", weldinfo_qs.count())
        # DEBUG: แสดงข้อมูลดิบของ weldinfo_qs
        weldinfo_by_date = list(weldinfo_qs.values('id', 'weld_date', 'jointno__size', 'jointno_id', 'jointno__jointno'))
        print('DEBUG:', weldinfo_by_date)
    except Exception as e:
        weldinfo_by_date = []
        weldinfo_by_date_error = str(e)

    context = {
        'projects': projects,
        'dashboard_data': dashboard_data,
        'selected_project': selected_project,
        'dwgno_summary': dwgno_summary,
        'spoolno_summary': spoolno_summary,
        'selected_dwgno': selected_dwgno,
        'dwgno_totals': dwgno_totals,
        'total_db': total_db,
        'total_db_shop': total_db_shop,
        'total_db_field': total_db_field,
        'remaining_db_shop': remaining_db_shop,
        'remaining_db_field': remaining_db_field,
        'remaining_db_all': remaining_db_all,
        'tpsts_percent': tpsts_percent,
        'tpsts_total': tpsts_total,
        'tp_package_summary': tp_package_summary,
        'tp_package_summary_all': tp_package_summary_all,
        'contractors': contractors,
        'selected_contractor': selected_contractor,
        'weldinfo_by_date': weldinfo_by_date,
        'weldinfo_by_date_error': weldinfo_by_date_error,
        'start_date': start_date,
        'finish_date': finish_date,
        'total_approved_joint_count': total_approved_joint_count,
        'total_approved_joint_size': total_approved_joint_size,
    }
    return render(request, 'dashboard.html', context)
 
#==========================================================================
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from ppms.models import Ndtinfo, JointInfo, WeldInfo

@login_required
def ndtcontrol_dashboard(request):
    # Summary statistics for welds
    weld_summary = (
        JointInfo.objects
        .values('dwgno__dwgno', 'dwgno__lineclass')
        .annotate(
            total_joints=Count('id'),
            completed_welds=Count('weldinfo', distinct=True),
            total_welders=Count(
                'weldinfo__welder_no1', distinct=True
            ) + Count(
                'weldinfo__welder_no2', distinct=True
            ) + Count(
                'weldinfo__welder_no3', distinct=True
            ) + Count(
                'weldinfo__welder_no4', distinct=True
            )
        )
        .order_by('dwgno__dwgno')
    )
    
    # Welder summary for welder_no1 to welder_no4
    welder_summary = (
        WeldInfo.objects
        .values(
            'jointno__dwgno__lineclass',
            'welder_no1__welderno',
            'welder_no2__welderno',
            'welder_no3__welderno',
            'welder_no4__welderno',
            'ndtinfo_set__ndt_result'
        )
        .filter(ndtinfo_set__ndt_result='Passed')  # กรองเฉพาะ NDT ที่ผ่าน
        .annotate(
            total_joints=Count('jointno', distinct=True),
            completed_welds=Count('id', filter=Q(weld_sts='completed')),
            total_welds=Count('id')
        )
        .order_by('jointno__dwgno__lineclass', 'welder_no1__welderno')
    )

    # Query for NDT No with status 'Requesting'
    ndt_requesting_list = Ndtinfo.objects.filter(ndt_result='Requesting')

    # Dashboard context
    context = {
        'total_ndt': Ndtinfo.objects.count(),
        'total_accepted': Ndtinfo.objects.filter(ndt_result='Accepted').count(),
        'total_rejected': Ndtinfo.objects.filter(ndt_result='Rejected').count(),
        'total_pending': Ndtinfo.objects.filter(ndt_result='Pending').count(),
        'weld_summary': weld_summary,
        'welder_summary': welder_summary,
        'total_welders': WeldInfo.objects.aggregate(
            total_welders=Count('welder_no1', distinct=True) +
                          Count('welder_no2', distinct=True) +
                          Count('welder_no3', distinct=True) +
                          Count('welder_no4', distinct=True)
        )['total_welders'],
        'ndt_requesting_list': ndt_requesting_list,  # เพิ่มรายการ NDT No ที่มีสถานะ Shooting
    }
    

    return render(request, 'ndtcontrol_dashboard.html', context)

#==========================================================================
from django.core.paginator import Paginator
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from ppms.models import JointInfo, Pjinfo

@login_required
def ndt_dashboard(request):
    # ตรวจสอบสิทธิ์ของผู้ใช้
    if request.user.is_superuser:
        user_projects = Pjinfo.objects.filter(status='approved')
    else:
        user_projects = Pjinfo.objects.filter(status='approved', allowed_users=request.user)

    selected_project_id = request.GET.get('project_id')
    search_lineclass = request.GET.get('search_lineclass', '').strip()
    search_ndt_method = request.GET.get('search_ndt_method', '').strip()
    search_ndt_result = request.GET.get('search_ndt_result', '').strip()
    search_welder_no = request.GET.get('search_welder_no', '').strip()
    jointinfo_summary = []  # ค่าเริ่มต้นเป็นข้อมูลว่าง

    if selected_project_id:
        if request.user.is_superuser:
            selected_project = get_object_or_404(Pjinfo, id=selected_project_id, status='approved')
        else:
            selected_project = get_object_or_404(Pjinfo, id=selected_project_id, status='approved', allowed_users=request.user)

        # กรองข้อมูล JointInfo (ไม่รวม JRP)
        jointinfo_query = JointInfo.objects.filter(dwgno__pjno=selected_project).exclude(jt_category__jtcategory='JRP')

        # เพิ่มการกรองตามคอลัมน์
        if search_lineclass:
            jointinfo_query = jointinfo_query.filter(dwgno__lineclass__icontains=search_lineclass)
        if search_ndt_method:
            jointinfo_query = jointinfo_query.filter(ndtinfo__ndt_method__ndtmethod__icontains=search_ndt_method)
        if search_ndt_result:
            jointinfo_query = jointinfo_query.filter(ndtinfo__ndt_result__icontains=search_ndt_result)
        if search_welder_no:
            jointinfo_query = jointinfo_query.filter(
                Q(weldinfo__welder_no1__welderno__icontains=search_welder_no) |
                Q(weldinfo__welder_no2__welderno__icontains=search_welder_no) |
                Q(weldinfo__welder_no3__welderno__icontains=search_welder_no) |
                Q(weldinfo__welder_no4__welderno__icontains=search_welder_no)
            )

        jointinfo_summary = (
            jointinfo_query
            .values(
                'dwgno__lineclass',
                'ndtinfo__ndt_method__ndtmethod',
                'ndtinfo__ndt_result',
                'weldinfo__welder_no1__welderno',
                'weldinfo__welder_no2__welderno',
                'weldinfo__welder_no3__welderno',
                'weldinfo__welder_no4__welderno',
            )
            .annotate(
                total_joints=Count('id', distinct=True),
                total_welds=Count('weldinfo', distinct=True),
                total_ndt_requests=Count('ndtinfo', distinct=True),
            )
            .order_by('dwgno__lineclass', 'ndtinfo__ndt_method__ndtmethod', 'ndtinfo__ndt_result')
        )

    # ใช้ Paginator เพื่อแบ่งหน้า
    paginator = Paginator(jointinfo_summary, 6)  # แบ่งหน้าให้แสดง 8 รายการต่อหน้า
    page_number = request.GET.get('page')  # รับหมายเลขหน้าจาก GET parameter
    page_obj = paginator.get_page(page_number)  # ดึงหน้าที่ต้องการ

    context = {
        'page_obj': page_obj,
        'user_projects': user_projects,
        'selected_project_id': selected_project_id,
        'search_lineclass': search_lineclass,
        'search_ndt_method': search_ndt_method,
        'search_ndt_result': search_ndt_result,
        'search_welder_no': search_welder_no,
    }

    return render(request, 'ndt_dashboard.html', context)

#=====================================================================================
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from ppms.models import Pjinfo, Dwginfo, FitupInfo, WeldInfo, Ndtinfo, JointInfo

@login_required
def dashboard_data(request):
    project_id = request.GET.get('project_id')

    try:
        if project_id:
            # Filter data for the selected project (ไม่รวม JRP)
            total_projects = 1  # Only the selected project
            total_drawings = Dwginfo.objects.filter(pjno_id=project_id).count()
            total_fitup = FitupInfo.objects.filter(
                dwgno__pjno__id=project_id, 
                fitup_sts='approved'
            ).exclude(dwgno__jointinfo__jt_category__jtcategory='JRP').distinct().count()
            total_welding = WeldInfo.objects.filter(
                dwgno__pjno__id=project_id, 
                weld_sts='approved'
            ).exclude(jointno__jt_category__jtcategory='JRP').count()
            total_ndt = Ndtinfo.objects.filter(
                dwgno__pjno__id=project_id
            ).exclude(dwgno__jointinfo__jt_category__jtcategory='JRP').distinct().count()
            total_jointno = JointInfo.objects.filter(
                dwgno__pjno__id=project_id
            ).exclude(jt_category__jtcategory='JRP').count()
        else:
            # Aggregate data for all projects (ไม่รวม JRP)
            total_projects = Pjinfo.objects.count()
            total_drawings = Dwginfo.objects.count()
            total_fitup = FitupInfo.objects.filter(
                fitup_sts='approved'
            ).exclude(dwgno__jointinfo__jt_category__jtcategory='JRP').distinct().count()
            total_welding = WeldInfo.objects.filter(
                weld_sts='approved'
            ).exclude(jointno__jt_category__jtcategory='JRP').count()
            total_ndt = Ndtinfo.objects.exclude(
                dwgno__jointinfo__jt_category__jtcategory='JRP'
            ).distinct().count()
            total_jointno = JointInfo.objects.exclude(
                jt_category__jtcategory='JRP'
            ).count()

        # Prepare the response data
        data = {
            'total_projects': total_projects,
            'total_drawings': total_drawings,
            'total_fitup': total_fitup,
            'total_welding': total_welding,
            'total_ndt': total_ndt,
            'total_jointno': total_jointno,
        }
        return JsonResponse(data)

    except Exception as e:
        # Handle unexpected errors
        return JsonResponse({'error': str(e)}, status=500)

#=====================================================================================
from django.core.paginator import Paginator
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from ppms.models import Ndtinfo, Pjinfo
from datetime import datetime, timedelta
from django.db.models import Q


@login_required
def dashboard_backlog(request):
    # ดึงรายการโปรเจกต์ที่ผู้ใช้มีสิทธิ์เข้าถึง
    if request.user.is_superuser:
        user_projects = Pjinfo.objects.filter(status='approved')
    else:
        user_projects = Pjinfo.objects.filter(status='approved', allowed_users=request.user)

    # รับค่า project_id และ search parameter จาก GET
    selected_project_id = request.GET.get('project_id')
    search_ndtno = request.GET.get('search_ndtno', '').strip()
    search_ndtmethod = request.GET.get('search_ndtmethod', '').strip()

    ndt_backlog = Ndtinfo.objects.filter(
        Q(ndt_result__iexact='Pending') &
        Q(ndtrepinfo__isnull=True)
    ).select_related('ndt_method').order_by('-ndt_date')

    # กรองข้อมูลตามโครงการที่เลือก (ไม่รวม JRP)
    if selected_project_id:
        selected_project = get_object_or_404(Pjinfo, id=selected_project_id, status='approved')
        ndt_backlog = ndt_backlog.filter(dwgno__pjno=selected_project).exclude(dwgno__jointinfo__jt_category__jtcategory='JRP')

    # Filter by NDT No
    if search_ndtno:
        ndt_backlog = ndt_backlog.filter(ndt_no__icontains=search_ndtno)

    # Filter by NDT Method
    if search_ndtmethod:
        ndt_backlog = ndt_backlog.filter(ndt_method__ndtmethod__icontains=search_ndtmethod)

    # ใช้ Paginator เพื่อแบ่งหน้า
    paginator = Paginator(ndt_backlog, 6)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)

    today = datetime.now().date()
    today_minus_2_days = today - timedelta(days=2)

    context = {
        'page_obj': page_obj,
        'user_projects': user_projects,
        'selected_project_id': selected_project_id,
        'today_minus_2_days': today_minus_2_days,
        'request': request,
    }

    return render(request, 'dashboard_backlog.html', context)


#=====================================================================================
@login_required
def welder_performance_dashboard(request):
    if request.user.is_superuser:
        user_projects = Pjinfo.objects.filter(status='approved')
    else:
        user_projects = Pjinfo.objects.filter(status='approved', allowed_users=request.user)

    selected_project_id = request.GET.get('project_id')

    if not selected_project_id:
        context = {
            'user_projects': user_projects,
            'selected_project_id': None,
            'welder_performance': None,
        }
        return render(request, 'welder_performance_dashboard.html', context)

    selected_project = get_object_or_404(Pjinfo, id=selected_project_id, status='approved')

    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')

    if start_date:
        start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
    if end_date:
        end_date = datetime.strptime(end_date, '%Y-%m-%d').date()

    ndt_data = Ndtinfo.objects.filter(
        ndt_method__ndtmethod='RT',
        dwgno__pjno=selected_project
    ).select_related('ndt_method', 'weldinfo')

    welder_performance = {}

    for ndt in ndt_data:
        ndt_rep = NdtRepinfo.objects.filter(ndt_no=ndt)
        if start_date and end_date:
            ndt_rep = ndt_rep.filter(report_date__range=(start_date, end_date))

        if not ndt_rep.exists():
            continue

        welders = [
            ndt.weldinfo.welder_no1,
            ndt.weldinfo.welder_no2,
            ndt.weldinfo.welder_no3,
            ndt.weldinfo.welder_no4,
        ]
        for welder in welders:
            if welder:
                if welder not in welder_performance:
                    welder_performance[welder] = {
                        'total_requesting': 0,
                        'total_film': 0,
                        'total_rejected': 0,
                        'reject_percentage': 0,
                        'reject_ratio': None,
                        'report_date': None,
                    }
                welder_performance[welder]['total_requesting'] += 1

                for rep in ndt_rep:
                    welder_performance[welder]['total_film'] += rep.tot_film or 0
                    welder_performance[welder]['total_rejected'] += rep.tot_reject or 0
                    welder_performance[welder]['report_date'] = rep.report_date

    for welder, data in welder_performance.items():
        if data['total_film'] > 0:
            data['reject_percentage'] = (data['total_rejected'] / data['total_film']) * 100
        else:
            data['reject_percentage'] = 0

        if data['total_film'] > 79:
            data['reject_ratio'] = (data['total_rejected'] / data['total_film']) * 100
        else:
            data['reject_ratio'] = None

    welder_no = request.GET.get('welder_no', '').strip()
    if welder_no:
        welder_performance = {
            k: v for k, v in welder_performance.items()
            if welder_no.lower() in str(k).lower()
        }

    page_number = request.GET.get('page', 1)
    paginator = Paginator(list(welder_performance.items()), 10)
    page_obj = paginator.get_page(page_number)

    context = {
        'user_projects': user_projects,
        'selected_project_id': selected_project_id,
        'welder_performance': welder_performance,
        'start_date': request.GET.get('start_date'),
        'end_date': request.GET.get('end_date'),
        'page_obj': page_obj,
    }

    return render(request, 'welder_performance_dashboard.html', context)

#=====================================================================================

from django.shortcuts import render
from django.db.models import Count
from ppms.models import WeldInfo
from ppms.models import WeldInfo, insrqinfo
from django.core.paginator import Paginator
from django.db.models import Count, Q
from ppms.models import WeldInfo, insrqinfo, JointInfo
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from ppms.models import Pjinfo, Ndtinfo, insrqinfo, JointInfo

@login_required
def welder_summary_dashboard(request):
    # ดึงรายการโปรเจกต์ที่ผู้ใช้มีสิทธิ์เข้าถึง
    if request.user.is_superuser:
        user_projects = Pjinfo.objects.filter(status='approved')
    else:
        user_projects = Pjinfo.objects.filter(status='approved', allowed_users=request.user)

    # รับค่า project_id จาก GET parameter
    selected_project_id = request.GET.get('project_id')

    # กรองข้อมูล Inspection Requests ตาม project_id
    if selected_project_id:
        selected_project = get_object_or_404(Pjinfo, id=selected_project_id, status='approved')
        inspection_requests = insrqinfo.objects.filter(lineclass__pjno=selected_project).select_related('lineclass', 'ndt_method')
    else:
        inspection_requests = insrqinfo.objects.all().select_related('lineclass', 'ndt_method')

    # Query ข้อมูลสำหรับ JointInfo Summary พร้อม filter ตาม search_jointloc และ search_welder1
    search_jointloc = request.GET.get('search_jointloc', '').strip()
    search_welder1 = request.GET.get('search_welder1', '').strip()
    jointinfo_query = JointInfo.objects.all()
    if selected_project_id:
        jointinfo_query = jointinfo_query.filter(dwgno__pjno=selected_project).exclude(jt_category__jtcategory='JRP')
    if search_jointloc:
        jointinfo_query = jointinfo_query.filter(weld_location__icontains=search_jointloc)
    if search_welder1:
        jointinfo_query = jointinfo_query.filter(weldinfo__welder_no1__welderno__icontains=search_welder1)

    jointinfo_summary = (
        jointinfo_query
        .values(
            'dwgno__lineclass',
            'weld_location',
            'ndtinfo__ndt_method__ndtmethod',  # ใช้ description จาก Ndtmethod
            'ndtinfo__ndt_result',
            'weldinfo__welder_no1__welderno',
            'weldinfo__welder_no2__welderno',
            'weldinfo__welder_no3__welderno',
            'weldinfo__welder_no4__welderno',
        )
        .annotate(
            total_joints=Count('id', distinct=True),
            total_welds=Count('weldinfo', distinct=True),
            total_ndt_requests=Count('ndtinfo', distinct=True),
        )
        .order_by('dwgno__lineclass', 'weld_location', 'ndtinfo__ndt_method__ndtmethod', 'ndtinfo__ndt_result')
    )
    # Paginate inspection_requests
    paginator_requests = Paginator(inspection_requests, 5)  # 5 items per page
    page_number_requests = request.GET.get('page_requests')
    page_requests = paginator_requests.get_page(page_number_requests)

   
    # ส่งข้อมูลไปยังเทมเพลต
    context = {
        'user_projects': user_projects,
        'selected_project_id': selected_project_id,
        'inspection_requests': inspection_requests,
        'jointinfo_summary': jointinfo_summary,
        'page_requests': page_requests,
       
    }
    return render(request, 'welder_summary_dashboard.html', context)



#=====================================================================================
from django.shortcuts import render

def meet_the_team(request):
    return render(request, 'meet_the_team.html')

#=====================================================================================
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Q
from ppms.models import Pjinfo, JointInfo, insrqinfo, InspRequireDwg
from ppms.forms import InspRequireDwgForm

@login_required
def welder_summary_dashboardByDwgno(request):
    # ดึงรายการโปรเจกต์ที่ผู้ใช้มีสิทธิ์เข้าถึง
    if request.user.is_superuser:
        user_projects = Pjinfo.objects.filter(status='approved')
    else:
        user_projects = Pjinfo.objects.filter(status='approved', allowed_users=request.user)

    selected_project_id = request.GET.get('project_id')
    selected_project = None
    if selected_project_id:
        selected_project = get_object_or_404(Pjinfo, id=selected_project_id, status='approved')

    # ฟอร์มสำหรับเพิ่ม/แก้ไข Inspection Requirement Drawing
    if request.method == 'POST':
        form = InspRequireDwgForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect(request.path_info + f'?project_id={selected_project_id}' if selected_project_id else request.path_info)
    else:
        form = InspRequireDwgForm()

    # กรองข้อมูล Inspection Requests ตาม project_id
    if selected_project:
        inspection_requests = InspRequireDwg.objects.filter(dwgno__pjno=selected_project).select_related('dwgno', 'ndt_method')
    else:
        inspection_requests = InspRequireDwg.objects.all().select_related('dwgno', 'ndt_method')

    # Query ข้อมูลสำหรับ JointInfo Summary (ไม่รวม JRP)
    jointinfo_query = JointInfo.objects.all()
    if selected_project:
        jointinfo_query = jointinfo_query.filter(dwgno__pjno=selected_project).exclude(jt_category__jtcategory='JRP')

    jointinfo_summary = (
        jointinfo_query 
        .values(
            'dwgno__dwgno',
            'weld_location',
            'ndtinfo__ndt_method__ndtmethod',
            'ndtinfo__ndt_result',
            'weldinfo__welder_no1__welderno',
            'weldinfo__welder_no2__welderno',
            'weldinfo__welder_no3__welderno',
            'weldinfo__welder_no4__welderno',
        )
        .annotate(
            total_joints=Count('id', distinct=True),
            total_welds=Count('weldinfo', distinct=True),
            total_ndt_requests=Count('ndtinfo', distinct=True),
        )
        .order_by('dwgno__dwgno', 'weld_location', 'ndtinfo__ndt_method__ndtmethod', 'ndtinfo__ndt_result')
    )

    # Paginate inspection_requests
    paginator_requests = Paginator(inspection_requests, 5)
    page_number_requests = request.GET.get('page_requests')
    page_requests = paginator_requests.get_page(page_number_requests)

    context = {
        'user_projects': user_projects,
        'selected_project_id': selected_project_id,
        'inspection_requests': inspection_requests,
        'jointinfo_summary': jointinfo_summary,
        'page_requests': page_requests,
        'form': form,
    }
    return render(request, 'welder_summary_dashboardByDwgno.html', context)
#=====================================================================================
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from pjms.models import Pjinfo
from crms.models import Crinfo
from ppms.models import FitupInfo, WeldInfo
from spms.models import WelderInfo
from django.db.models import Q
from django.utils import timezone

def time_since(dt):
    if not dt:
        return "-"
    now = timezone.now()
    diff = now - dt
    total_seconds = int(diff.total_seconds())
    days = total_seconds // 86400
    hours = (total_seconds % 86400) // 3600
    minutes = (total_seconds % 3600) // 60

    parts = []
    if days > 0:
        parts.append(f"{days} days--") 
    if hours > 0:
        parts.append(f"{hours} hours--")
    if minutes > 0:
        parts.append(f"{minutes} minutes--")
    if not parts:
        return "just now"
    return " ".join(parts) + " ago"

@login_required
def dashboard_pending(request):
    """
    Dashboard showing pending items that need approval based on user's project permissions
    """
    user = request.user
    
    # ===== กำหนดโปรเจคที่ผู้ใช้มีสิทธิ์เข้าถึง =====
    if user.is_superuser:
        user_projects = Pjinfo.objects.all()
        user_contractors = Crinfo.objects.all()
    else:
        # โปรเจคที่ผู้ใช้มีสิทธิ์
        user_projects = Pjinfo.objects.filter(
            Q(allowed_users=user) | Q(allowed_groups__in=user.groups.all())
        ).distinct()
        
        # Contractors ที่เกี่ยวข้องกับโปรเจคที่ผู้ใช้มีสิทธิ์
        user_contractors = Crinfo.objects.filter(
            Q(allowed_users=user) | Q(allowed_groups__in=user.groups.all()) |
            Q(pjno__in=user_projects)
        ).distinct()

    # ===== Pending Projects (Pjinfo) =====
    pending_projects = Pjinfo.objects.filter(
        status='pending',
        id__in=user_projects.values_list('id', flat=True)
    ).distinct()
    
    pending_projects_count = pending_projects.count()
    pending_projects_with_time = [
        {
            "obj": p,
            "time_since": time_since(getattr(p, "updated_at", getattr(p, "created_at", None)))
        }
        for p in pending_projects[:10]  # จำกัด 10 รายการ
    ]

    # ===== Pending Contractor Records (Crinfo) =====
    pending_crs = Crinfo.objects.none()
    pending_crs_count = 0
    
    # ตรวจสอบสิทธิ์ในการอนุมัติ contractor
    if user.is_superuser or user.groups.filter(name='CRMSApproved').exists():
        pending_crs = Crinfo.objects.filter(
            cr_status='pending',
            id__in=user_contractors.values_list('id', flat=True)
        ).distinct()
        pending_crs_count = pending_crs.count()
    
    pending_crs_with_time = [
        {
            "obj": c,
            "time_since": time_since(getattr(c, "updated_at", getattr(c, "created_at", None)))
        }
        for c in pending_crs[:10]
    ]

    # ===== Pending FitupInfo =====
    pending_fitups = FitupInfo.objects.none()
    pending_fitups_count = 0
    
    if user.is_superuser or user.groups.filter(name='FitupApproved').exists():
        # กรองเฉพาะ FitupInfo ที่อยู่ในโปรเจคที่ผู้ใช้มีสิทธิ์
        pending_fitups = FitupInfo.objects.filter(
            fitup_sts='waiting for approval',
            dwgno__pjno__in=user_projects,
            dwgno__ctr__in=user_contractors
        ).select_related('dwgno', 'dwgno__pjno', 'dwgno__ctr').distinct()
        
        pending_fitups_count = pending_fitups.count()
    
    pending_fitups_with_time = [
        {
            "obj": f,
            "time_since": time_since(getattr(f, "updated_at", getattr(f, "created_at", None)))
        }
        for f in pending_fitups[:10]
    ]

    # ===== Pending WeldInfo =====
    pending_welds = WeldInfo.objects.none()
    pending_welds_count = 0
    
    if user.is_superuser or user.groups.filter(name='WeldApproved').exists():
        # กรองเฉพาะ WeldInfo ที่อยู่ในโปรเจคที่ผู้ใช้มีสิทธิ์
        pending_welds = WeldInfo.objects.filter(
            weld_sts='waiting for approval',
            jointno__dwgno__pjno__in=user_projects,
            jointno__dwgno__ctr__in=user_contractors
        ).select_related('jointno', 'jointno__dwgno', 'jointno__dwgno__pjno', 'jointno__dwgno__ctr').distinct()
        
        pending_welds_count = pending_welds.count()
    
    pending_welds_with_time = [
        {
            "obj": w,
            "time_since": time_since(getattr(w, "updated_at", getattr(w, "created_at", None)))
        }
        for w in pending_welds[:10]
    ]

    # ===== Pending WelderInfo =====
    pending_welders = WelderInfo.objects.none()
    pending_welders_count = 0
    
    if user.is_superuser or user.groups.filter(name='WelderApproved').exists():
        # กรองเฉพาะ WelderInfo ที่เกี่ยวข้องกับ contractors ที่ผู้ใช้มีสิทธิ์
        pending_welders = WelderInfo.objects.filter(
            wd_sts='pending',
            crid__in=user_contractors
        ).select_related('crid').distinct()
        
        pending_welders_count = pending_welders.count()
    
    pending_welders_with_time = [
        {
            "obj": wd,
            "time_since": time_since(getattr(wd, "updated_at", getattr(wd, "created_at", None)))
        }
        for wd in pending_welders[:10]
    ]

    # ===== Context Response =====
    context = {
        'username': user.get_full_name() or user.username,
        'pending_projects_count': pending_projects_count,
        'pending_projects_with_time': pending_projects_with_time,
        'pending_crs_count': pending_crs_count,
        'pending_crs_with_time': pending_crs_with_time,
        'pending_fitups_count': pending_fitups_count,
        'pending_fitups_with_time': pending_fitups_with_time,
        'pending_welds_count': pending_welds_count,
        'pending_welds_with_time': pending_welds_with_time,
        'pending_welders_count': pending_welders_count,
        'pending_welders_with_time': pending_welders_with_time,
        # เพิ่มข้อมูลสำหรับ debug (optional)
        'user_projects_count': user_projects.count() if not user.is_superuser else 'All',
        'user_contractors_count': user_contractors.count() if not user.is_superuser else 'All',
    }

    return render(request, 'dashboard_pending.html', context)
#=====================================================================================

from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from ppms.models import WeldInfo, Ndtinfo, WelderInfo, Pjinfo, Dwginfo, Crinfo,Ndtmethod
from django.db.models import Count, Max

@login_required
def welder_summary_ndtn_dashboard(request):
    user = request.user

    # Superuser เห็นทุกโปรเจคและทุก ctr
    if user.is_superuser or user.is_staff:
        user_projects = Pjinfo.objects.filter(status='approved')
        allowed_crinfos = Crinfo.objects.all()
    else:
        allowed_crinfos = Crinfo.objects.filter(allowed_users=user)
        user_projects = Pjinfo.objects.filter(
            status='approved',
            dwginfo__ctr__in=allowed_crinfos
        ).distinct()

    selected_project_id = request.GET.get('project_id')
    selected_lineclass = request.GET.get('lineclass', '')
    selected_project = None
    if selected_project_id:
        selected_project = get_object_or_404(Pjinfo, id=selected_project_id, status='approved')
        if not (user.is_superuser or user.is_staff) and selected_project not in user_projects:
            return render(request, 'no_permission.html')

    # filter welds ตามโปรเจคที่เลือกและ dwgno ที่ ctr ถูกจำกัดสิทธิ์
    welds = WeldInfo.objects.filter(weld_sts='approved')
    if selected_project:
        welds = welds.filter(
            jointno__dwgno__pjno=selected_project,
            jointno__dwgno__ctr__in=allowed_crinfos
        )
        if selected_lineclass:
            welds = welds.filter(jointno__dwgno__lineclass=selected_lineclass)

    # กรอง lineclass ตามสิทธิ์ของผู้ใช้
    if selected_project:
        lineclasses = WeldInfo.objects.filter(
            jointno__dwgno__pjno=selected_project,
            jointno__dwgno__ctr__in=allowed_crinfos
        ).values_list('jointno__dwgno__lineclass', flat=True).distinct()
    else:
        lineclasses = []
    insrq_no = None
    if selected_project:
        from ppms.models import insrqinfo
        insrq = insrqinfo.objects.filter(lineclass__pjno=selected_project).first()
        if insrq:
            insrq_no = insrq.insrq_no
    summary = []
    for welder_field in ['welder_no1', 'welder_no2', 'welder_no3', 'welder_no4']:
        qs = (
            welds
            .exclude(**{f"{welder_field}__isnull": True})
            .values(
                f"{welder_field}__welderno",
                "jointno__weld_location",
                "jointno__dwgno__lineclass"
            )
            .annotate(
                total_welds=Count('id'),
                last_weld_date=Max('welding_date')
            )
        )
        for row in qs:
            welder_no = row.get(f"{welder_field}__welderno")
            weld_location = row.get("jointno__weld_location")
            lineclass = row.get("jointno__dwgno__lineclass")
            if not welder_no or not weld_location or not lineclass:
                continue

            weldinfo_ids = list(
                welds.filter(**{welder_field: WelderInfo.objects.get(welderno=welder_no)},
                             jointno__weld_location=weld_location,
                             jointno__dwgno__lineclass=lineclass
                ).values_list('id', flat=True)
            )
            ndt_methods = (
                Ndtinfo.objects.filter(weldinfo_id__in=weldinfo_ids)
                .values_list('ndt_method__ndtmethod', flat=True).distinct()
            )
            for method in ndt_methods:
                weldinfo_with_method = Ndtinfo.objects.filter(
                    weldinfo_id__in=weldinfo_ids,
                    ndt_method__ndtmethod=method
                ).values_list('weldinfo_id', flat=True).distinct()
                total_welds = len(weldinfo_with_method)

                joint_filter = {
                    welder_field: WelderInfo.objects.get(welderno=welder_no),
                    'jointno__dwgno__lineclass': lineclass,
                    'weld_sts': 'approved',
                    'jointno__dwgno__pjno': selected_project if selected_project else None,
                    'jointno__dwgno__ctr__in': allowed_crinfos
                }

                joint_count_field = WeldInfo.objects.filter(
                    **joint_filter,
                    jointno__weld_location='FIELD'
                ).values('jointno').distinct().count()

                joint_count_shop = WeldInfo.objects.filter(
                    **joint_filter,
                    jointno__weld_location='SHOP'
                ).values('jointno').distinct().count()

                ndt_passed = Ndtinfo.objects.filter(
                    weldinfo_id__in=weldinfo_ids, ndt_method__ndtmethod=method, ndt_result='Passed'
                ).count()
                ndt_failed = Ndtinfo.objects.filter(
                    weldinfo_id__in=weldinfo_ids, ndt_method__ndtmethod=method, ndt_result='Failed'
                ).count()
                ndt_pending = Ndtinfo.objects.filter(
                    weldinfo_id__in=weldinfo_ids, ndt_method__ndtmethod=method, ndt_result='Pending'
                ).count()

                # ดึง percent ใน loop นี้
                percent = None
                if selected_project:
                    from ppms.models import insrqinfo
                    percent_obj = insrqinfo.objects.filter(
                        lineclass__pjno=selected_project,
                        lineclass__lineclass=lineclass,
                        ndt_method__ndtmethod=method
                    ).first()
                    if percent_obj:
                        percent = percent_obj.percent

                summary.append({
                    'welder_no': welder_no,
                    'weld_location': weld_location,
                    'lineclass': lineclass,
                    'ndt_method': method,
                    'total_welds': total_welds,
                    'joint_count_field': joint_count_field,
                    'joint_count_shop': joint_count_shop,
                    'ndt_passed': ndt_passed,
                    'ndt_failed': ndt_failed,
                    'ndt_pending': ndt_pending,
                    'last_weld_date': row['last_weld_date'],
                    'percent': percent,
                })

    summary = sorted(summary, key=lambda x: (x['welder_no'], x['weld_location'], x['lineclass'], x['ndt_method']))
    
    context = {
        'welder_summary': summary,
        'projects': user_projects,
        'selected_project_id': selected_project_id,
        'lineclasses': lineclasses,
        'selected_lineclass': selected_lineclass,
        'insrq_no': insrq_no,
    }
    return render(request, 'welder_summary_ndtn_dashboard.html', context)