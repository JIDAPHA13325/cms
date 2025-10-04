from django.db import models
from pjms.models import Pjinfo
from spms.models import WelderInfo,tpsts,jt_category
from crms.models import Crinfo
from django.contrib.auth.models import User
from spms.models import (JoTyinfo, WeldProcess, WeldCons, pipematerial, MaterialsGrd,
                          WelderInfo, Ndtmethod,IsnpDType)
from datetime import datetime
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db.models import Q
from django.core.exceptions import ValidationError
from django.utils import timezone
from django.contrib.auth.models import Group
#===============================================================================================
 

class Dwginfo(models.Model):
   
    linetype_choices = [
        ('AG', 'AG '),
        ('UG', 'UG'),   
 
        
    ]
    id = models.AutoField(primary_key=True)  # Primary key ที่เป็น AutoField
    pjno = models.ForeignKey(Pjinfo, on_delete=models.CASCADE)  # ดึงข้อมูล pjno จาก Pjinfo
    ctr = models.ForeignKey(Crinfo, on_delete=models.CASCADE, null=True, blank=True)  # ดึงข้อมูล ctr จาก Crinfo
    dwgno = models.CharField(max_length=50, unique=True)  # หมายเลขแบบ (ID!)
    areaUnit = models.CharField(max_length=100, default='', blank=True, null=True)  # หน่วยพื้นที่
    pidNo = models.CharField(max_length=100, default='', blank=True, null=True)    # หมายเลข PID
    lineno = models.CharField(max_length=50)  # หมายเลขไลน์
    lineclass = models.CharField(max_length=50) # ประเภทไลน์
    shtno = models.CharField(max_length=10)  # หมายเลขแผ่น
    revno = models.CharField(max_length=10)  
    insu_type = models.CharField(max_length=50)  
    test_media = models.CharField(max_length=50)
    test_prs = models.CharField(max_length=10, default='0.00')  # ความดันทดสอบ
    fluid = models.CharField(max_length=50) 
    paintcode = models.CharField(max_length=50, default='', blank=True, null=True)  # รหัสสีทางเคมี 
    linetype = models.CharField(max_length=50, choices= linetype_choices,default= 'AG' ,blank=True,null=True)  # ประเภทของเส้นท่อ
    str_catg = models.CharField(max_length=50, default='', blank=True, null=True)  # หมวดหมู่ของเส้นท่อ
    calc_no = models.CharField(max_length=50, default='', blank=True, null=True)  # หมายเลขการคำนวณ
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_drawings')  # ผู้สร้าง
    created_at = models.DateTimeField(auto_now_add=True)  # วันที่สร้าง
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='updated_drawings')  # ผู้แก้ไข
    updated_at = models.DateTimeField(auto_now=True)  # วันที่แก้ไข
    #status = models.CharField(max_length=10, default='active')  # สถานะของข้อมูล (active/inactive)
    #user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)  # ผู้ใช้ที่เกี่ยวข้อง
    allowed_groups = models.ManyToManyField(Group, blank=True)

    def __str__(self):
        return f"{self.dwgno}-{self.lineclass}"  # แสดงข้อมูลที่ต้องการในหน้าเว็บ

    class Meta:
        unique_together = ('pjno', 'dwgno','lineclass','shtno','revno')  # กำหนดให้ pjno และ dwgno เป็น unique together
        ordering = ['id']  # เรียงลำดับตาม id จากน้อยไปมาก
        permissions = [
            ("can_view_dwginfo", "Can view drawing information"),
            ("can_add_dwginfo", "Can add drawing information"),
            ("can_edit_dwginfo", "Can edit drawing information"),
            ("can_delete_dwginfo", "Can delete drawing information"),
        ]
 
#===============================================================================================
class insrqinfo(models.Model):
     

    id = models.AutoField(primary_key=True)    
    lineclass = models.ForeignKey(Dwginfo, on_delete=models.CASCADE)
    ndt_method = models.ForeignKey(Ndtmethod, on_delete=models.CASCADE)  # NDT method (e.g., RT, UT, PT, MT)
    percent = models.DecimalField(max_digits=5, decimal_places=0,default=0)  # Acceptance percentage
    #paintsystem = models.CharField(max_length=50, null=True, blank=True)  # Painting system
    insrq_no = models.CharField(max_length=50)  # Inspection Request Number   
    wps_no = models.CharField(max_length=20, null=True, blank=True)  # WPS Number
    refer_doc = models.FileField(upload_to='insrq_docs/', blank=False, null=False, default='insrq_docs/default.pdf')  # Field for uploading the report file 
    insp_atta = models.FileField(upload_to='insp_docs/', blank=True, null=True)  # Inspection attachment file
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)  # ผู้ใช้ที่เกี่ยวข้อง
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_insrqinfos')
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='updated_insrqinfos')
    created_at = models.DateTimeField(auto_now_add=True, null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)
    class Meta:        
        permissions = [
            ("can_view_insrqinfo", "Can view Inspection Request information"),
            ("can_add_insrqinfo", "Can add Inspection Request information"),
            ("can_edit_insrqinfo", "Can edit Inspection Request information"),
            ("can_delete_insrqinfo", "Can delete Inspection Request information"),
           
        ]
    def __str__(self):
        return f"{self.wps_no}"  # แสดงข้อมูลที่ต้องการในหน้าเว็บ
#============================================================================================

from django.core.exceptions import ValidationError

class SpoolInfo(models.Model):
    id = models.AutoField(primary_key=True)
    dwgno = models.ForeignKey(Dwginfo, on_delete=models.CASCADE)
    tpno = models.CharField(max_length=20, blank=True, null=True)  # หมายเลข TP
    spoolno = models.CharField(max_length=5)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)  # ผู้ใช้ที่เกี่ยวข้อง
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_spoolinfos')
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='updated_spoolinfos')

    class Meta:
        unique_together = ('dwgno', 'tpno','spoolno')
        permissions = [
            ("can_view_spoolinfo", "Can view spool information"),
            ("can_add_spoolinfo", "Can add spool information"),
            ("can_edit_spoolinfo", "Can edit spool information"),
            ("can_delete_spoolinfo", "Can delete spool information"),
        ]

    def clean(self):
        # ตรวจสอบ unique_together
        if SpoolInfo.objects.filter(dwgno=self.dwgno, spoolno=self.spoolno).exclude(pk=self.pk).exists():
            raise ValidationError("This combination of Drawing No and Spool No already exists.")


    def __str__(self):
        return f"{self.dwgno} - {self.spoolno}- {self.tpno}"  # แสดงข้อมูลที่ต้องการในหน้าเว็บ
    
   


#===============================================================================================
def get_default_jt_category():
    """Get default JORG category"""
    try:
        from spms.models import jt_category
        return jt_category.objects.get(jtcategory='JORG').pk
    except:
        return None

from django.core.validators import RegexValidator
class JointInfo(models.Model):
    location_choices = [
        ('----------', '----------'),
        ('SHOP', 'SHOP'),
        ('FIELD', 'FIELD'),
    ]
   
    id = models.AutoField(primary_key=True)
    dwgno = models.ForeignKey(Dwginfo, on_delete=models.CASCADE)
    spoolno = models.ForeignKey(SpoolInfo, on_delete=models.CASCADE)
    jointno = models.CharField(
    max_length=10,
    validators=[
        RegexValidator(
            regex=r'^(?:[GD]*[TP]*[0-9]+|[0-9]*[JK]+|[0-9]*[CMRSFEV]+([12])?|TR[0-9]+|RP[0-9]+|SE[0-9]+|DU[0-9]+)$',            
            message='Please enter only numeric values and the letters 0-9C (Cutting Joint), 0-9M (Modification Joint), 0-9R (Repairing Joint),TR0-9 (Truniun Joint),DU0-9 (Dummy Joint),RP0-9 (Reinforcement Joint),SE0-9 (Shoe Joint), which correspond to the standard and renewed joint number procedures.',
            code='invalid_jointno'
        )
    ]
)
    jointtype = models.ForeignKey(JoTyinfo, on_delete=models.CASCADE)
    weld_location = models.CharField(max_length=10,choices=location_choices,default= '----------')  # Update to CharField
    mats = models.ForeignKey(pipematerial, on_delete=models.CASCADE)
    matsgrade = models.ForeignKey(MaterialsGrd, on_delete=models.CASCADE)
    #weldcons = models.ForeignKey(WeldCons, on_delete=models.CASCADE)  # Update to ForeignKey
    wps_no = models.CharField(max_length=100, blank=True, null=True)
    weldprocess = models.ForeignKey(WeldProcess, on_delete=models.CASCADE)  # Update to ForeignKey
    size = models.DecimalField(max_digits=8, decimal_places=3)
    sch = models.CharField(max_length=10, blank=True, null=True)     
    wallthk = models.DecimalField(max_digits=5, decimal_places=2)  # Update to DecimalField
    jt_category = models.ForeignKey('spms.jt_category', on_delete=models.CASCADE, null=True, blank=True, default=get_default_jt_category, verbose_name='Joint Category', help_text='Select joint category (Default: JORG)')
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)  # ผู้ใช้ที่เกี่ยวข้อง
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_jointinfos')
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='updated_jointinfos')

    @property 
    def size_display(self):
        # แปลงเป็น string แล้วตัด 0 ที่ไม่จำเป็นด้านขวา
        value = f"{self.size:.3f}".rstrip('0').rstrip('.')
        return value
    class Meta:
        unique_together = ('dwgno', 'spoolno', 'jointno')

 
    class Meta:
        unique_together = ('dwgno', 'spoolno', 'jointno')
        permissions = [
            ("can_view_jointinfo", "Can view joint information"),
            ("can_add_jointinfo", "Can add joint information"),
            ("can_edit_jointinfo", "Can edit joint information"),
            ("can_delete_jointinfo", "Can delete joint information"),
        ]
 

   

    def __str__(self):
        return f"{self.dwgno.dwgno} - {self.spoolno.spoolno} - {self.jointno}"
    

#===============================================================================================


class JcaInfo(models.Model):
    
    STATUS_CHOICES = [
            ('Waiting for Approval', 'Waiting for Approval'),
            ('Approved', 'Approved'),
            ('Rejected', 'Rejected'),
            ('Cancelled', 'Cancelled'),
        ]

    id = models.AutoField(primary_key=True)
    dwgno = models.ForeignKey(Dwginfo, on_delete=models.CASCADE)
    spoolno = models.ForeignKey(SpoolInfo, on_delete=models.CASCADE)
    jca_no = models.CharField(max_length=50, blank=True)  # ไม่ต้องใส่ null=True เพราะจะกำหนดเอง
    jca_date = models.DateField(default=timezone.now)  # วันที่ JCA
    jca_sts = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Waiting for Approval')
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_jcainfos')
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='updated_jcainfos')
    create_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('dwgno', 'spoolno', 'jca_no')
        permissions = [
            ("can_view_jcainfo", "Can view JCA information"),
            ("can_add_jcainfo", "Can add JCA information"),
            ("can_edit_jcainfo", "Can edit JCA information"),
            ("can_delete_jcainfo", "Can delete JCA information"),
        ]

    def save(self, *args, **kwargs):
        if not self.jca_no:
            date_str = self.jca_date.strftime("%d-%m-%y")

            # นับจำนวน JCA ที่มี dwgno, spoolno และ jca_date ตรงกัน
            existing_count = JcaInfo.objects.filter(
                dwgno=self.dwgno,
                spoolno=self.spoolno,
                jca_date=self.jca_date
            ).count() + 1  # บวก 1 เพื่อให้เริ่มที่ 001

            run_number = f"{existing_count:03d}"  # แปลงเป็นเลข 3 หลัก เช่น 001
            self.jca_no = f"{self.dwgno.dwgno}-{self.spoolno.spoolno}-{date_str}-{run_number}"

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.dwgno.dwgno} - {self.spoolno.spoolno} - {self.jca_no}"



#===============================================================================================


from django.db import models

class FitupInfo(models.Model):
    STATUS_CHOICES = [
        ('waiting for approval', 'waiting for approval'),
        ('approved', 'approved'),
        ('rejected', 'rejected'),
    ]
    id = models.AutoField(primary_key=True)
    dwgno = models.ForeignKey(Dwginfo, on_delete=models.CASCADE, related_name='fitupinfo_dwgno')  # ชี้ไปที่ Dwginfo
    spoolno = models.ForeignKey(SpoolInfo, on_delete=models.CASCADE, related_name='fitupinfo_spoolno')  # ชี้ไปที่ SpoolInfo
    jointno = models.ForeignKey(JointInfo, on_delete=models.CASCADE, related_name='fitupinfo_jointno')  # ชี้ไปที่ JointInfo
    mh1 = models.CharField(max_length=50)
    mh2 = models.CharField(max_length=50)
    fitup_date = models.DateField(null=True, blank=True)
    fitup_sts  = models.CharField(max_length=20, choices=STATUS_CHOICES, default='waiting for approval')
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_fitups')
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)  # ผู้ใช้ที่เกี่ยวข้อง
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_fitupinfos')
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='updated_fitupinfos')
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='fitup_approved_by')  # ผู้อนุมัติ
    rejected_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='fitup_rejected_by')  # ผู้ปฏิเสธ
    created_at = models.DateTimeField(auto_now_add=True)   # วันที่สร้าง
    updated_at = models.DateTimeField(auto_now=True) 
    class Meta:
        unique_together = ('jointno', 'mh1', 'mh2')
        permissions = [
            ("can_view_fitupinfo", "Can view fitup information"),
            ("can_add_fitupinfo", "Can add fitup information"),
            ("can_edit_fitupinfo", "Can edit fitup information"),
            ("can_delete_fitupinfo", "Can delete fitup information"),
            ("can_approve_fitupinfo", "Can approve fitup information"),
            ("can_reject_fitupinfo", "Can reject fitup information"),
            ("can_export_fitupinfo", "Can export fitup information"),
        ]

    def __str__(self):
        return f"{self.dwgno.dwgno} - {self.spoolno.spoolno} - {self.jointno.jointno}"
    
    # เพิ่มเมธอดสำหรับ Approved
    def approve(self):
        self.fitup_sts = 'approved'
        self.save()

    # เพิ่มเมธอดสำหรับ Rejected
    def reject(self):
        self.fitup_sts = 'rejected'
        self.save()

    def has_weldinfo(self):
        return WeldInfo.objects.filter(
            dwgno=self.dwgno,
            spoolno=self.spoolno,
            jointno=self.jointno
        ).exists()

#===============================================================================================

class WeldInfo(models.Model):

    WELD_STATUS_CHOICES = [
        ('waiting for approval', 'Waiting for approval'),
        ('approved', 'Approved'),
        ('rejected', 'rejected'),
    ]    
    deg_of_weld_choices = [
               
       
        ('0-90', '0-90'),
        ('0-180', '0-180'),
        ('0-270', '0-270'),
        ('0-360', '0-360'), 
        ('90-180','90-180'),
        ('90-270','90-270'),
        ('180-270','180-270'),
        ('180-360','180-360'),
        ('270-360','270-360'),
        
        
    ] 
 
    id = models.AutoField(primary_key=True)  # Primary key
    dwgno = models.ForeignKey(Dwginfo, on_delete=models.CASCADE)
    spoolno = models.ForeignKey(SpoolInfo, on_delete=models.CASCADE)
    jointno = models.ForeignKey(JointInfo, on_delete=models.CASCADE)
    welder_no1 = models.ForeignKey(WelderInfo, on_delete=models.CASCADE,related_name='weldinfo_welder1',null=True,blank=True )  # ForeignKey to WelderInfo
    deg_of_weld1 = models.CharField(max_length=20,choices=deg_of_weld_choices,null=True,blank=True)     # ForeignKey to WelderInfo
    welder_no2 = models.ForeignKey(WelderInfo, on_delete=models.CASCADE,related_name='weldinfo_welder2',null=True,blank=True )  
    deg_of_weld2 = models.CharField(max_length=20,choices=deg_of_weld_choices,null=True,blank=True)       # ForeignKey to WelderInfo
    welder_no3 = models.ForeignKey(WelderInfo, on_delete=models.CASCADE,related_name='weldinfo_welder3',null=True,blank=True)
    deg_of_weld3 = models.CharField(max_length=20,choices=deg_of_weld_choices,null=True,blank=True)         # ForeignKey to WelderInfo
    welder_no4 = models.ForeignKey(WelderInfo, on_delete=models.CASCADE,related_name='weldinfo_welder4',null=True,blank=True )
    deg_of_weld4 = models.CharField(max_length=20,choices=deg_of_weld_choices,null=True,blank=True)         # ForeignKey to WelderInfo
    welding_date = models.DateField()  # Date of welding
    welding_VTdate = models.DateField()  # Date of welding
    weld_sts = models.CharField(
        max_length=20, choices=WELD_STATUS_CHOICES, default='waiting for approval'
    )  # Status of the weld
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)  # ผู้ใช้ที่เกี่ยวข้อง
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_weldinfos')
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='updated_weldinfos')
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='weld_approved_by')  # ผู้อนุมัติ
    rejected_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='weld_rejected_by')  # ผู้ปฏิเสธ
    created_at = models.DateTimeField(auto_now_add=True)   # วันที่สร้าง
    updated_at = models.DateTimeField(auto_now=True) 
    class Meta:
        unique_together = ('dwgno', 'spoolno', 'jointno')
        permissions = [
            ("can_view_weldinfo", "Can view weld information"), 
            ("can_add_weldinfo", "Can add weld information"),
            ("can_edit_weldinfo", "Can edit weld information"),
            ("can_delete_weldinfo", "Can delete weld information"),
            ("can_approve_weldinfo", "Can approve weld information"),
            ("can_reject_weldinfo", "Can reject weld information"),
            ('can_override_weldinfo', 'Can override weld information actions'),
            ("can_export_weldinfo", "Can export weld information"),
        ]
    ordering = ['id']  # จัดเรียงตาม ID
    def __str__(self):
        return f"{self.dwgno.dwgno} - {self.spoolno.spoolno} - {self.jointno.jointno}"  # แสดงข้อมูลที่ต้องการในหน้าเว็บ


     # เพิ่มเมธอดสำหรับ Approved
    def approve(self):
        from django.utils import timezone
        self.weld_sts = 'approved'
        self.welding_VTdate = timezone.now().date()  # เพิ่มบรรทัดนี้
        self.save() 

    # เพิ่มเมธอดสำหรับ Rejected
    def reject(self):
        self.weld_sts = 'rejected'
        self.save()

    def clean(self):
        super().clean()

        # รวบรวมค่า Degree Of Weld ทั้งหมด
        degrees = {
            'deg_of_weld1': self.deg_of_weld1,
            'deg_of_weld2': self.deg_of_weld2,
            'deg_of_weld3': self.deg_of_weld3,
            'deg_of_weld4': self.deg_of_weld4,
        }

        # กรองค่า None, ว่าง และเลข 0 ออก
        filtered_degrees = {key: value for key, value in degrees.items() if value and value != '0'}

        # ตรวจสอบว่ามีค่าซ้ำหรือไม่
        seen = {}
        duplicates = []
        for field, value in filtered_degrees.items():
            if value in seen:
                duplicates.append(field)
                duplicates.append(seen[value])
            else:
                seen[value] = field

        # เพิ่มข้อผิดพลาดในฟิลด์ที่ซ้ำกัน
        if duplicates:
            for field in set(duplicates):  # ใช้ set เพื่อไม่ให้ฟิลด์ซ้ำกันในข้อผิดพลาด
                raise ValidationError({field: "This value is duplicated with another field."})

 
#===============================================================================================

 

class Ndtinfo(models.Model):
    ndt_sts_choices = [ 
        ('Pending', 'Pending'),             
        ('Passed', 'Passed'),
        ('Failed', 'Failed'),
        
    ]
    cond_CHOICES = [
        ('Cover Pass', 'Cover Pass'),
        ('Bevel,Root,Pass,Cover Pass', 'Bevel,Root,Pass,Cover Pass'),
        
    ]
    ph_ndt_sts = [
        ('Before RT', 'Before RT'),
        ('After RT', 'After RT'),
        ('Before&After Welding', 'Before&After Welding'),
          
    ] 
    ndt_rq_sts_choices = [     
        ('Select', 'Select'), 
        ('Shooting', 'Shooting'), 
        ('Re-Shooting', 'Re-Shooting'),   
        ('Requesting', 'Requesting'),      
        ('First Product', 'First Product'),        
    ]
    wd_pur_choices = [
        ('First Product', 'First Product'), 
        ('Normal', 'Normal'),
        
    ]
   
    id = models.AutoField(primary_key=True)  # Primary key
    dwgno = models.ForeignKey(Dwginfo, on_delete=models.CASCADE)
    spoolno = models.ForeignKey(SpoolInfo, on_delete=models.CASCADE)
    jointno = models.ForeignKey(JointInfo, on_delete=models.CASCADE)
    welder_no1 = models.ForeignKey(WeldInfo, on_delete=models.CASCADE, related_name='ndtinfo_welder_no1', null=True, blank=True)
    deg_of_weld1 = models.ForeignKey(WeldInfo,on_delete=models.CASCADE, related_name ='ndtinfo_dwg_of_weld1', null=True, blank=True)
    deg_of_weld2 = models.ForeignKey(WeldInfo,on_delete=models.CASCADE, related_name ='ndtinfo_dwg_of_weld2', null=True, blank=True)
    deg_of_weld3 = models.ForeignKey(WeldInfo,on_delete=models.CASCADE, related_name ='ndtinfo_dwg_of_weld3', null=True, blank=True)
    deg_of_weld4 = models.ForeignKey(WeldInfo,on_delete=models.CASCADE, related_name ='ndtinfo_dwg_of_weld4', null=True, blank=True)
    welder_no2 = models.ForeignKey(WeldInfo, on_delete=models.CASCADE, related_name='ndtinfo_welder_no2', null=True, blank=True)  # Welder number 2
    welder_no3 = models.ForeignKey(WeldInfo, on_delete=models.CASCADE, related_name='ndtinfo_welder_no3', null=True, blank=True)  # Welder number 3
    welder_no4 = models.ForeignKey(WeldInfo, on_delete=models.CASCADE, related_name='ndtinfo_welder_no4', null=True, blank=True)  # Welder number 4
    ndt_no = models.CharField(max_length=50)  # NDT number
    ndt_method = models.ForeignKey(Ndtmethod, on_delete=models.CASCADE)  # NDT method (e.g., RT, UT, PT, MT)
    jnt_cond = models.CharField(max_length=30, choices=cond_CHOICES, default='Cover Pass')  # Result of NDT
    ndt_rq_sts = models.CharField(max_length=20, choices=ndt_rq_sts_choices,default='Select')  # Status of NDT request
    wd_pur = models.CharField(max_length=20, choices=wd_pur_choices,default='Normal')  # Status of weld
    ndt_result = models.CharField(max_length=20, choices=ndt_sts_choices,default='Pending')  # Result of NDT
    ndt_date = models.DateField()  # Date of NDT 
    ph_detail = models.CharField(max_length=250, blank=True, null=True)  # PH detail   
    ph_ndt_sts = models.CharField(max_length=20, choices= ph_ndt_sts,blank=True, null=True)
    ndt_addpurpose = models.CharField(max_length=100, blank=True, null=True)  # Additional purpose of NDT 
    
    weldinfo = models.ForeignKey(
        WeldInfo, 
        on_delete=models.CASCADE,
        related_name='ndtinfo_set',  # ใช้ related_name เพื่อสร้างความสัมพันธ์ย้อนกลับ
        null=True,
        blank=True
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)  # ผู้ใช้ที่เกี่ยวข้อง
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_ndtinfos')
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='updated_ndtinfos')
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='ndt_approved_by')  # ผู้อนุมัติ
    rejected_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='ndt_rejected_by')  # ผู้ปฏิเสธ
     
   

    class Meta:
        unique_together = ('dwgno', 'spoolno', 'jointno', 'ndt_method')
        permissions = [
            ("can_view_ndtinfo", "Can view NDT information"),    # เปลี่ยนจาก ndtshinfo เป็น ndtinfo
            ("can_add_ndtinfo", "Can add NDT information"),      # เปลี่ยนจาก ndtshinfo เป็น ndtinfo
            ("can_edit_ndtinfo", "Can edit NDT information"),    # เปลี่ยนจาก ndtshinfo เป็น ndtinfo
            ("can_delete_ndtinfo", "Can delete NDT information"),# เปลี่ยนจาก ndtshinfo เป็น ndtinfo
            ("can_approve_ndtinfo", "Can approve NDT information"),# เปลี่ยนจาก ndtshinfo เป็น ndtinfo
            ("can_reject_ndtinfo", "Can reject NDT information"), # เปลี่ยนจาก ndtshinfo เป็น ndtinfo
            ("can_export_ndtinfo", "Can export NDT information")

        ]

    def save(self, *args, **kwargs):
        if not self.ndt_no:
            # ดึงเดือนและปีปัจจุบัน
            current_date = datetime.now()
            month_year = current_date.strftime("%m%y")  # รูปแบบ MMYY

            # ดึงชื่อ NDT Method
            method_code = self.ndt_method.ndtmethod[:2].upper()  # ใช้ 2 ตัวแรกของ NDT Method

            # หาเลขลำดับถัดไป โดยกรองตามเดือนและ method
            last_ndt = Ndtinfo.objects.filter(
                ndt_method=self.ndt_method,
                ndt_no__contains=month_year + method_code
            ).order_by('id').last()

            if last_ndt and last_ndt.ndt_no:
                last_sequence = int(last_ndt.ndt_no[-3:])  # ดึงเลข 3 หลักสุดท้าย
                next_sequence = f"{last_sequence + 1:03d}"  # เพิ่มเลขลำดับถัดไป
            else:
                next_sequence = "001"  # เริ่มต้นที่ 001

            # สร้าง ndt_no รูปแบบใหม่: MMYY-XX-NNN (XX=NDT Method, NNN=Sequence)
            self.ndt_no = f"{month_year}{method_code}{next_sequence}"

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.dwgno.dwgno} - {self.spoolno.spoolno} - {self.jointno.jointno} - {self.ndt_no} - {self.ndt_method}"  # แสดงข้อมูลที่ต้องการในหน้าเว็บ
    





#===============================================================================================

class NdtRepinfo(models.Model):
    
    id = models.AutoField(primary_key=True)  # Primary key
    ndt_no = models.ForeignKey(
        Ndtinfo, 
        on_delete=models.CASCADE,
        related_name='ndtrepinfo'  # Add unique related_name
    )
    ndt_result = models.CharField(  # Change from ForeignKey to CharField
        max_length=20,
        choices=Ndtinfo.ndt_sts_choices,
        default='Shooting'
    )
    report_no = models.CharField(max_length=50)  # Report number
   
    # ...existing code...
    
    tot_film = models.IntegerField(
        validators=[
            MinValueValidator(0),
            MaxValueValidator(100)
        ],
        help_text="Total number of films",
        null=True,
        blank=True,
        default=0  # Add default value
    )
    
    tot_accpt = models.IntegerField(
        validators=[
            MinValueValidator(0),
            MaxValueValidator(100)
        ],
        help_text="Number of accepted films",
        null=True,
        blank=True,
        default=0  # Add default value
    )
    
    tot_reject = models.IntegerField(
        validators=[
            MinValueValidator(0),
            MaxValueValidator(100)
        ],
        help_text="Automatically calculated: Total Films - Accepted Films",
        null=True,
        blank=True,
        editable=False,
        default=0  # Add default value
    )
    

    def clean(self):
        super().clean()
        # Check if NDT method is RT
        if self.ndt_no.ndt_method.ndtmethod == 'RT':
            if self.tot_film is None:
                raise ValidationError({'tot_film': 'Total films is required for RT method'})
            if self.tot_accpt is None:
                raise ValidationError({'tot_accpt': 'Accepted films is required for RT method'})
        else:
            # If not RT, set all film-related fields to None
            self.tot_film = None
            self.tot_accpt = None
            self.tot_reject = None

    def save(self, *args, **kwargs):
        # Calculate tot_reject before saving
        if self.ndt_no.ndt_method.ndtmethod == 'RT' and self.tot_film is not None:
            if self.tot_accpt is not None:
                if self.tot_accpt > self.tot_film:
                    raise ValidationError("Number of accepted films cannot be greater than total films")
                self.tot_reject = self.tot_film - self.tot_accpt
            else:
                # If tot_accpt is 0, set tot_reject equal to tot_film
                self.tot_reject = self.tot_film
        else:
            self.tot_reject = None

        super().save(*args, **kwargs)

    @property
    def percent_accpt(self):
        """Calculate acceptance percentage"""
        if self.ndt_no.ndt_method.ndtmethod == 'RT' and self.tot_film > 0:
            percentage = (self.tot_accpt / self.tot_film) * 100 if self.tot_accpt else 0
            return f"{percentage:.2f}%"
        return "N/A"

    @property
    def percent_reject(self):
        """Calculate rejection percentage"""
        if self.tot_film and self.tot_film > 0:
            percentage = ((self.tot_reject or self.tot_film) / self.tot_film) * 100
            return f"{percentage:.2f}%"
        return "N/A"
            
    # ...rest of the existing code...
   
    report_date = models.DateField()  # Date of the report
    report_by = models.ForeignKey(User, on_delete=models.CASCADE)  # User who created the report
    report_file = models.FileField(upload_to='ndt_reports/', blank=False, null=False, default='ndt_reports/default.pdf')  # Field for uploading the report file
    created_at = models.DateTimeField(auto_now_add=True)  # Timestamp when the report is created
    updated_at = models.DateTimeField(auto_now=True)  # Timestamp when the report is last updated
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_ndtreportinfos')
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='updated_ndtreportinfos')
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='ndtrep_approved_by')  # ผู้อนุมัติ
    rejected_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='ndtrep_rejected_by')  # ผู้ปฏิเสธ

   
    class Meta:
        permissions = [
            ("can_view_ndtreportinfo", "Can view NDT reportinfo"),
            ("can_add_ndtreportinfo", "Can add NDT reportinfo"),
            ("can_edit_ndtreportinfo", "Can edit NDT reportinfo"),
            ("can_delete_ndtreportinfo", "Can delete NDT reportinfo"),
            ("can_approve_ndtreportinfo", "Can approve NDT reportinfo"),
            ("can_reject_ndtreportinfo", "Can reject NDT reportinfo"),
        ]

    def __str__(self):
        return f"NDT Report for {self.ndt_no}"  # Changed from self.ndtinfo.ndt_no to self.ndt_no
    

#===============================================================================================



class HistorySheet(models.Model):
    """
    Model สำหรับเก็บข้อมูล History Sheet โดยรวบรวมข้อมูลจากทุกตารางที่เกี่ยวข้อง
    """
    id = models.AutoField(primary_key=True)
    
    # Project Information
    project = models.ForeignKey(
        Pjinfo,
        on_delete=models.CASCADE,
        related_name='history_sheets'
    )
    
    # Drawing Information 
    drawing = models.ForeignKey(
        Dwginfo,
        on_delete=models.CASCADE,
        related_name='history_sheets'
    )
    # Spool Information
    spool = models.ForeignKey(
        SpoolInfo,
        on_delete=models.CASCADE,
        related_name='history_sheets'
    )
    
    # Joint Information
    joint = models.ForeignKey(
        JointInfo,
        on_delete=models.CASCADE,
        related_name='history_sheets'
    )

    # Fitup Information
    fitup = models.ForeignKey(
        FitupInfo,
        on_delete=models.CASCADE,
        related_name='history_sheets',
        null=True,
        blank=True
    )

    # Welding Information
    weld = models.ForeignKey(
        WeldInfo,
        on_delete=models.CASCADE,
        related_name='history_sheets',
        null=True,
        blank=True
    )

    # NDT Information
    ndt = models.ForeignKey(
        Ndtinfo,
        on_delete=models.CASCADE,
        related_name='history_sheets',
        null=True,
        blank=True
    )

    # NDT Report Information
    ndt_report = models.ForeignKey(
        NdtRepinfo,
        on_delete=models.CASCADE,
        related_name='history_sheets',
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='history_sheets'
    )
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_history_sheets'
    )   
    updated_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='updated_history_sheets'
    )
    approved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='history_sheet_approved_by'
    )  # ผู้อนุมัติ
    rejected_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='history_sheet_rejected_by'
    )  # ผู้ปฏิเสธ

    class Meta:
        ordering = ['drawing', 'joint__jointno']
        permissions = [
            ("can_view_history_sheet", "Can view history sheet"),
            ("can_generate_history_sheet", "Can generate history sheet"),
            ("can_export_history_sheet", "Can export history sheet"),
        ]

    def __str__(self):
        return f"History Sheet - {self.drawing.dwgno} - {self.joint.jointno}"

    @property
    def get_project_info(self):
        """Return project related information"""
        return {
            'project_no': self.project.pjno,
            'project_name': self.project.pjname,
            'client': self.project.client
        }

    @property
    def get_drawing_info(self):
        """Return drawing related information"""
        return {
            'drawing_no': self.drawing.dwgno,
            'line_no': self.drawing.lineno,
            'line_class': self.drawing.lineclass,
            'sheet_no': self.drawing.shtno,
            'revision': self.drawing.revno
        }
    
    @property
    def get_spool_info(self):
        """Return spool related information"""
        return {
            'spool_no': self.spool.spoolno,
            'pid_no': self.spool.dwgno.pidNo,
            'area_unit': self.spool.dwgno.areaUnit
        }

    @property 
    def get_joint_info(self):
        """Return all joint related information from JointInfo model"""
        return {
            'joint_no': self.joint.jointno,
            'size': self.joint.size,
            'schedule': self.joint.sch,
            'wall_thickness': self.joint.wallthk,
            'weld_process': self.joint.weldprocess,
            'joint_type': self.joint.jointtype,
            'weld_location': self.joint.weld_location,
            'materials': self.joint.mats,
            'materials_grade': self.joint.matsgrade,
            'weld_consumable': self.joint.weldcons,
            'drawing_no': self.joint.dwgno.dwgno,
            'spool_no': self.joint.spoolno.spoolno,
            'line_class': self.joint.dwgno.lineclass,
            'line_no': self.joint.dwgno.lineno,
            'project_no': self.joint.dwgno.pjno.pjno,
            'created_date': self.joint.created_at if hasattr(self.joint, 'created_at') else None,
            'updated_date': self.joint.updated_at if hasattr(self.joint, 'updated_at') else None
        }

    @property
    def get_weld_info(self):
        """Return welding related information"""
        if self.weld:
            return {
                'welder_no1': self.weld.welder_no1,
                'welder_no2': self.weld.welder_no2,
                'welder_no3': self.weld.welder_no3,
                'welder_no4': self.weld.welder_no4,
                'weld_date': self.weld.welding_date,
                'vt_date': self.weld.welding_VTdate,
                'status': self.weld.weld_sts
            }
        return None

    @property
    def get_ndt_info(self):
        """Return NDT related information"""
        if self.ndt and self.ndt_report:
            return {
                'ndt_no': self.ndt.ndt_no,
                'ndt_method': self.ndt.ndt_method,
                'ndt_result': self.ndt.ndt_result,
                'ndt_date': self.ndt.ndt_date,
                'report_no': self.ndt_report.report_no,
                'report_date': self.ndt_report.report_date
            }
        return None
    




#====================================================================================================== 

class qrspinfo(models.Model):
    paint_choices = [
        ('Fresh Steel', 'Fresh Steel'),
        ('Primer Coat', 'Primer Coat'),
        ('Intermediate Coat', 'Intermediate Coat'),
        ('Top Coat', 'Top Coat'),
    ]
    sp_sts_choices = [
        ('Fabricating', 'Fabricating'),
        ('Released', 'Released'),
    ]
    
    location_choices = [
        ('Fabricating', 'Fabricating'),
        ('Fabricated', 'Fabricated'),
        ('Workshop Laydown', 'Workshop Laydown'),
        ('Site Laydown', 'Site Laydown'),
        ('Installed', 'Installed'),
    ] 
    
    id = models.AutoField(primary_key=True)
    dwgno = models.ForeignKey(Dwginfo, on_delete=models.CASCADE)
    spoolno = models.ForeignKey(SpoolInfo, on_delete=models.CASCADE)
    sp_sts = models.CharField(max_length=20, choices=sp_sts_choices, default='Fabricating') 
    paint_sts = models.CharField(max_length=50,choices=paint_choices, null=True, blank=True)          
    qr_code = models.CharField(max_length=255, unique=True)
    current_location = models.CharField(max_length=50, choices=location_choices, null=True, blank=True)
    last_scanned = models.DateTimeField(null=True, blank=True)
    location_history = models.JSONField(default=list, blank=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)  # ผู้ใช้ที่เกี่ยวข้อง
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_qrspinfos')
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='updated_qrspinfos')
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='qrspinfo_approved_by')  # ผู้อนุมัติ
    rejected_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='qrspinfo_rejected_by')  # ผู้ปฏิเสธ

    class Meta:
        unique_together = ('dwgno', 'spoolno',)
        permissions = [
            ("can_view_qrspinfo", "Can view QR code information"),
            ("can_add_qrspinfo", "Can add QR code information"),
            ("can_edit_qrspinfo", "Can edit QR code information"),
            ("can_delete_qrspinfo", "Can delete QR code information"),
            ("can_generate_qrspinfo", "Can generate QR code information"),
            ("can_scan_qrspinfo", "Can scan QR code information"),
            ("can_release_qrspinfo", "Can release QR code information"),
            ("can_update_qrspinfo", "Can update QR code information"),

        ]

    def __str__(self):
        return f"{self.dwgno.dwgno} - {self.spoolno.spoolno} "
    

#############




#===========================================================================================


class NdtBkInfo(models.Model):
    id = models.AutoField(primary_key=True)    
    ndt_no = models.ForeignKey(Ndtinfo, on_delete=models.CASCADE)
    ndt_method = models.ForeignKey(Ndtmethod, on_delete=models.CASCADE)  # NDT method (e.g., RT, UT, PT, MT)
    ndt_result = models.CharField(max_length=20)  # Result of NDT
    ndt_date = models.DateField()  # Date of NDT
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)  # ผู้ใช้ที่เกี่ยวข้อง
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_ndtbkinfos')
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='updated_ndtbkinfos')
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='ndtbkinfo_approved_by')  # ผู้อนุมัติ
    rejected_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='ndtbkinfo_rejected_by')  # ผู้ปฏิเสธ
    class Meta:
        unique_together = ('ndt_no', 'ndt_method')
        permissions = [
            ("can_view_ndtbkinfo", "Can view NDT backup information"),
            ("can_add_ndtbkinfo", "Can add NDT backup information"),
            ("can_edit_ndtbkinfo", "Can edit NDT backup information"),
            ("can_delete_ndtbkinfo", "Can delete NDT backup information"),
        ]



#===========================================================================
class qrsp(models.Model):
    paint_choices = [
        ('Fresh Steel', 'Fresh Steel'),
        ('Primer Coat', 'Primer Coat'),
        ('Intermediate Coat', 'Intermediate Coat'),
        ('Top Coat', 'Top Coat'),
    ]
    sp_sts_choices = [
        ('Fabricating', 'Fabricating'),
        ('Released', 'Released'),
    ]
    
    location_choices = [       
        ('Workshop', 'Workshop'),
        ('Workshop Laydown', 'Workshop Laydown'),
        ('Site Laydown', 'Site Laydown'),
        ('Paint Shop', 'Paint Shop'),
        ('Installed', 'Installed'),
    ]
    id = models.AutoField(primary_key=True)  # Primary key
    dwgno = models.ForeignKey(Dwginfo, on_delete=models.CASCADE)  # Foreign key to Dwginfo
    spoolno = models.ForeignKey(SpoolInfo, on_delete=models.CASCADE)  # Foreign key to SpoolInfo 
    sp_sts = models.CharField(max_length=20, choices=sp_sts_choices, null=True, blank=True) 
    paint_sts = models.CharField(max_length=50,choices=paint_choices, null=True, blank=True)
    sp_location = models.CharField(max_length=50, choices=location_choices, null=True, blank=True)    
    latitude = models.DecimalField(max_digits=20, decimal_places=10, null=True, blank=True)  # Latitude
    longitude = models.DecimalField(max_digits=20, decimal_places=10, null=True, blank=True)  # Longitude
    location_history = models.JSONField(default=list, blank=True)  # JSON field to store location history
    created_at = models.DateTimeField(auto_now_add=True)  # Timestamp when the QR code is created
    updated_at = models.DateTimeField(auto_now=True)  # Timestamp when the QR code is last updated
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)  # User who created the QR code
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_qrsp')
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='updated_qrsp')
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='qrsp_approved_by')  # ผู้อนุมัติ
    rejected_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='qrsp_rejected_by')  # ผู้ปฏิเสธ
    class Meta:
        permissions = [
            ("can_view_qrsp", "Can view QR code"),
            ("can_add_qrsp", "Can add QR code"),
            ("can_edit_qrsp", "Can edit QR code"),
            ("can_delete_qrsp", "Can delete QR code"),
        ]

    def __str__(self):
        return self.qr_code  # แสดงข้อมูลที่ต้องการในหน้าเว็บ
#===========================================================================
class DwgFconInfo(models.Model):
    id = models.AutoField(primary_key=True)  # Primary key
    dwgno = models.ForeignKey(Dwginfo, on_delete=models.CASCADE)  # Foreign key to Dwginfo
    version = models.PositiveIntegerField(default=1)  # Version number
    file = models.FileField(upload_to='dwg_fcon_files/', blank=False, null=False, default='dwg_fcon_files/default.pdf')  # เก็บไฟล์เอกสาร
    is_approved = models.BooleanField(default=False)  # เพิ่มฟิลด์สำหรับสถานะการอนุมัติ
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)  # User who created the record
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_dwgfconinfo')
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='updated_dwgfconinfo')
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='dwgfconinfo_approved_by')  # ผู้อนุมัติ
    rejected_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='dwgfconinfo_rejected_by')  # ผู้ปฏิเสธ
    class Meta:
        unique_together = ('dwgno', 'version')  # Ensure unique dwgno and version combination
        permissions = [
            ("can_view_dwgfconinfo", "Can view dwg version information"),
            ("can_add_dwgfconinfo", "Can add dwg version information"),
            ("can_edit_dwgfconinfo", "Can edit dwg version information"),
            ("can_delete_dwgfconinfo", "Can delete dwg version information"),
        ]

    def save(self, *args, **kwargs):
        if not self.pk:  # If this is a new record
            last_version = DwgFconInfo.objects.filter(dwgno=self.dwgno).order_by('-version').first()
            self.version = (last_version.version + 1) if last_version else 1
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.dwgno.dwgno} - Version {self.version}"  # Display dwgno and version

    @property
    def latest_version(self):
        """ดึงข้อมูลเวอร์ชันล่าสุด"""
        return DwgFconInfo.objects.filter(dwgno=self.dwgno).order_by('-version').first()

    @property
    def previous_version(self):
        """ดึงข้อมูลเวอร์ชันก่อนหน้า"""
        return DwgFconInfo.objects.filter(dwgno=self.dwgno, version=self.version - 1).first()
    

#============================================================================

from django.contrib.auth.models import User
class InspDoc(models.Model):
    id = models.AutoField(primary_key=True)  # Primary key
    #dwgno = models.ForeignKey(Dwginfo, on_delete=models.CASCADE)  
    insp_type = models.ForeignKey(IsnpDType, on_delete=models.CASCADE)  # Foreign key to InspType model
    insp_no = models.CharField(max_length=50,unique=True)  # Inspection document number
    insp_file = models.FileField(upload_to='insp_docs/', blank=False, null=False, default='insp_docs/default.pdf') # Field for uploading the inspection document file
    insp_date = models.DateField()  # Date of the inspection document
    created_at = models.DateTimeField(auto_now_add=True)  # Timestamp when the inspection document is created
    updated_at = models.DateTimeField(auto_now=True)  # Timestamp when the inspection document is last updated
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='insp_docs')  # User who created the inspection document
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_inspdocs')
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='updated_inspdocs')
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='inspdoc_approved_by')  # ผู้อนุมัติ
    rejected_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='inspdoc_rejected_by')  # ผู้ปฏิเสธ

    class Meta:
        permissions = [
            ("can_view_inspdoc", "Can view inspection document"),
            ("can_add_inspdoc", "Can add inspection document"),
            ("can_edit_inspdoc", "Can edit inspection document"),
            ("can_delete_inspdoc", "Can delete inspection document"),
        ]

    def __str__(self):
        return self.insp_no  # Display inspection document number
    

#============================================================================
class TpdocInfo(models.Model):
    id = models.AutoField(primary_key=True)  # Primary key      
    tpdoc_no = models.OneToOneField(SpoolInfo, on_delete=models.CASCADE)# Test Pack document number
    tpdoc_file = models.FileField(upload_to='tp_docs/', blank=False, null=False, default='tp_docs/default.pdf')  # Field for uploading the Test Pack document file
    tpdoc_date = models.DateField(blank=True, null=True)  # Date of the Test Pack document
    created_at = models.DateTimeField(auto_now_add=True)  # Timestamp when the Test Pack document is created
    updated_at = models.DateTimeField(auto_now=True)  # Timestamp when the Test Pack document is last updated
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tp_docs')  # User who created the Test Pack document
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_tpdocs')
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='updated_tpdocs')
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='tpdoc_approved_by')  # ผู้อนุมัติ
    rejected_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='tpdoc_rejected_by')  # ผู้ปฏิเสธ

    class Meta:
        permissions = [
            ("can_view_tpdoc", "Can view test pack document"),
            ("can_add_tpdoc", "Can add test pack document"),
            ("can_edit_tpdoc", "Can edit test pack document"), 
            ("can_delete_tpdoc", "Can delete test pack document"),
        ]

    def __str__(self):
        if self.tpdoc_no:
            dwgno = str(self.tpdoc_no.dwgno.dwgno) if self.tpdoc_no.dwgno else ""
            spoolno = self.tpdoc_no.spoolno if self.tpdoc_no.spoolno else ""
            tpno = self.tpdoc_no.tpno if self.tpdoc_no.tpno else ""
            return f"{dwgno} - {spoolno} - {tpno}"
        return f"TPDocInfo {self.id}"
    
#============================================================================


class LcPriority(models.Model):
    id = models.AutoField(primary_key=True)  # Primary key
    lineclass = models.ForeignKey(Dwginfo, on_delete=models.CASCADE)  # Drawing No    
    priority = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(500)],
        help_text="Priority level (1-500)"
    )  # Priority level (1-500)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='lcpriority_created_by')  # User who created the priority
    updated_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='lcpriority_updated_by', null=True, blank=True)  # User who last updated the priority
    created_at = models.DateTimeField(auto_now_add=True)  # Timestamp when the priority is set
    updated_at = models.DateTimeField(auto_now=True)  # Timestamp when the priority is last updated
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)  # User who set the priority
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_lcpriorities')
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='updated_lcpriorities')
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='lcpriority_approved_by')  # ผู้อนุมัติ
    rejected_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='lcpriority_rejected_by')  # ผู้ปฏิเสธ

    class Meta:
        unique_together = ('lineclass', 'priority')  # Fixed typo here
        permissions = [
            ("can_view_lcpriority", "Can view LC priority"),
            ("can_add_lcpriority", "Can add LC priority"),
            ("can_edit_lcpriority", "Can edit LC priority"),
            ("can_delete_lcpriority", "Can delete LC priority"),
        ]

    def __str__(self):
        return f"{self.lineclass} - {self.priority}"  # Display information in a readable format
    


#============================================================================
class InspRequireDwg(models.Model):
    id = models.AutoField(primary_key=True)  # Primary key
    dwgno = models.ForeignKey(Dwginfo, on_delete=models.CASCADE)  # Foreign key to Dwginfo
    ndt_method = models.ForeignKey(Ndtmethod, on_delete=models.CASCADE)  # Foreign key to InspType model
    percent= models.CharField(max_length=50)  # Whether inspection is required for this drawing
    inspectio_no = models.CharField(max_length=50, unique=True)  # Inspection requirement number
    wps_no = models.CharField(max_length=50, blank=True, null=True)  # WPS number
    paint_system = models.CharField(max_length=50, blank=True, null=True)  # Paint system
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='insprequir_created_by')  # User who created the inspection requirement
    updated_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='insprequir_updated_by', null=True, blank=True)  # User who last updated the inspection requirement         
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)  # User who created the record
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_insprequirs')
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='updated_insprequirs')
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='insprequir_approved_by')  # ผู้อนุมัติ
    rejected_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='insprequir_rejected_by')  # ผู้ปฏิเสธ

    class Meta:
        unique_together = ('dwgno', 'ndt_method')  # Ensure unique combination of dwgno and insp_type
        permissions = [
            ("can_view_insprequir", "Can view inspection requirements"),
            ("can_add_insprequir", "Can add inspection requirements"),
            ("can_edit_insprequir", "Can edit inspection requirements"),
            ("can_delete_insprequir", "Can delete inspection requirements"),
        ]

    def __str__(self):
        return f"{self.dwgno.dwgno} - "  # Display drawing number and inspection type
    
 
#============================================================================

class TpstsInfo(models.Model):
    id = models.AutoField(primary_key=True)  # Primary key
    tpno = models.ForeignKey(SpoolInfo, on_delete=models.CASCADE)  # Foreign key to SpoolInfo
    tpsts = models.ForeignKey(tpsts, on_delete=models.CASCADE)  # Test Pack status (required)py 
    tpatta = models.FileField(upload_to='tp_atta/', blank=True, null=True, default='tp_atta/default.pdf')  # Field for uploading Test Pack attachment   
    tpsts_date = models.DateField()  # Date of the Test Pack status
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)  # User who created the record
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_tpstsinfos')
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='updated_tpstsinfos')
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='tpstsinfo_approved_by')  # ผู้อนุมัติ
    rejected_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='tpstsinfo_rejected_by')  # ผู้ปฏิเสธ

    class Meta:
        permissions = [
            ("can_view_tpstsinfo", "Can view Test Pack status information"),
            ("can_add_tpstsinfo", "Can add Test Pack status information"),
            ("can_edit_tpstsinfo", "Can edit Test Pack status information"),
            ("can_delete_tpstsinfo", "Can delete Test Pack status information"),
        ]

    def __str__(self):
        return f"{self.tpno.spoolno} - {self.tpsts}"  # Display spool number and Test Pack status
    
#=============================================================================