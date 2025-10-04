from django.db import models
from crms.models import Crinfo
from django.core.exceptions import ValidationError
from pjms.models import Pjinfo
from django.contrib.auth.models import User
from django.utils import timezone

class WeldProcess(models.Model):
    name = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True, null=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='weldprocess_created_by', null=True, blank=True)
    updated_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='weldprocess_updated_by', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    

    def __str__(self):
        return self.name

    class Meta:
        permissions = [
            ("can_view_weldprocessin", "Can view weld processin"),
            ("can_add_weldprocessin", "Can add weld processin"),
            ("can_edit_weldprocessin", "Can edit weld processin"),
            ("can_delete_weldprocessin", "Can delete weld processin"),
        ]



class pipematerial(models.Model):
    id = models.AutoField(primary_key=True)
    material = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True, null=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='pipematerial_created_by', null=True, blank=True)
    updated_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='pipematerial_updated_by', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.material

    class Meta:
        permissions = [
            ("can_view_pipematerial", "Can view pipe material"),
            ("can_add_pipematerial", "Can add pipe material"),
            ("can_edit_pipematerial", "Can edit pipe material"),
            ("can_delete_pipematerial", "Can delete pipe material"),
        ]


class WelderInfo(models.Model):
    STATUS_CHOICES = [
        ('pending', 'pending'),
        ('approved', 'approved'),
        ('rejected', 'rejected'), 
    ]
    id = models.AutoField(primary_key=True)
    #pjno = models.ForeignKey(Pjinfo, on_delete=models.CASCADE)
    crid = models.ForeignKey(Crinfo, on_delete=models.CASCADE)
    welderno = models.CharField(max_length=10, unique=True)
    nameFL = models.CharField(max_length=100)
    qf_mats = models.ForeignKey(pipematerial, on_delete=models.CASCADE)
    qf_size = models.CharField(max_length=20)
    citizenid = models.TextField(max_length=13, unique=True)
    attatch = models.FileField(upload_to='uploads/',blank=True, null=True)
    wd_sts = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='welderinfo_created_by', null=True, blank=True)
    updated_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='welderinfo_updated_by', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    approved_by = models.ForeignKey(User, related_name='welderinfo_approved_by', on_delete=models.SET_NULL, null=True, blank=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    rejected_by = models.ForeignKey(User, related_name='welderinfo_rejected_by', on_delete=models.SET_NULL, null=True, blank=True)
    rejected_at = models.DateTimeField(null=True, blank=True)


    

    def __str__(self):
        return f"{self.welderno}"

    class Meta:
        permissions = [
            ("can_view_welderinfo", "Can view welder information"),
            ("can_add_welderinfo", "Can add welder information"),
            ("can_edit_welderinfo", "Can edit welder information"),
            ("can_delete_welderinfo", "Can delete welder information"),
            ("can_approve_welderinfo", "Can approve welder information"),
            ("can_reject_welderinfo", "Can reject welder information"),
        ]
    





class JoTyinfo(models.Model):
    id = models.AutoField(primary_key=True)
    jointtype = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True, null=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='jotyinfo_created_by', null=True, blank=True)
    updated_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='jotyinfo_updated_by', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.jointtype

    class Meta:
        permissions = [
            ("can_view_jotyinfo", "Can view joint type info"),
            ("can_add_jotyinfo", "Can add joint type info"),
            ("can_edit_jotyinfo", "Can edit joint type info"),
            ("can_delete_jotyinfo", "Can delete joint type info"),
        ]


class MaterialsGrd(models.Model):
    id = models.AutoField(primary_key=True)
    matsgrade = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True, null=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='materialsgrd_created_by', null=True, blank=True)
    updated_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='materialsgrd_updated_by', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.matsgrade

    class Meta:
        permissions = [
            ("can_view_materialsgrd", "Can view materials grade"),
            ("can_add_materialsgrd", "Can add materials grade"),
            ("can_edit_materialsgrd", "Can edit materials grade"),
            ("can_delete_materialsgrd", "Can delete materials grade"),
        ]


class WeldCons(models.Model):
    id = models.AutoField(primary_key=True)
    weldcons = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True, null=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='weldcons_created_by', null=True, blank=True)
    updated_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='weldcons_updated_by', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    def __str__(self):
        return self.weldcons

    class Meta:
        permissions = [
            ("can_view_weldcons", "Can view weld consumables"),
            ("can_add_weldcons", "Can add weld consumables"),
            ("can_edit_weldcons", "Can edit weld consumables"),
            ("can_delete_weldcons", "Can delete weld consumables"),
        ]


class Size(models.Model):
    id = models.AutoField(primary_key=True)
    size = models.DecimalField(max_digits=8, decimal_places=3)
    sch = models.CharField(max_length=10)
    wallthk = models.DecimalField(max_digits=6, decimal_places=2)
    description = models.TextField(blank=True, null=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='size_created_by', null=True, blank=True)
    updated_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='size_updated_by', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def size_display(self):
        # แปลงเป็น string แล้วตัด 0 ที่ไม่จำเป็นด้านขวา
        value = f"{self.size:.3f}".rstrip('0').rstrip('.')
        return value
    def __str__(self):
        return f"{self.size} - {self.sch} - {self.wallthk}"

    class Meta:
        permissions = [
            ("can_view_size", "Can view size"),
            ("can_add_size", "Can add size"),
            ("can_edit_size", "Can edit size"),
            ("can_delete_size", "Can delete size"),
        ] 



class Ndtmethod(models.Model):
    id = models.AutoField(primary_key=True)
    ndtmethod = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True, null=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ndtmethod_created_by', null=True, blank=True)
    updated_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ndtmethod_updated_by', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.ndtmethod

    class Meta:
        permissions = [
            ("can_view_ndtmethod", "Can view NDT method"),
            ("can_add_ndtmethod", "Can add NDT method"),
            ("can_edit_ndtmethod", "Can edit NDT method"),
            ("can_delete_ndtmethod", "Can delete NDT method"),
        ]



#====================================================================================
from django.db import models

class ProsCons(models.Model):
    cei = models.TextField(max_length=255,verbose_name="Construction experience impact",blank=False,null=False)
    cip = models.TextField(max_length=255,verbose_name="Construction Improved Present",blank=False,null=False)
    pei = models.TextField(max_length=255,verbose_name="Project experience impact",blank=False,null=False)
    remarks = models.TextField(max_length=255,verbose_name="Remarks")    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='proscons_created_by', null=True, blank=True)
    updated_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='proscons_updated_by', null=True, blank=True)
    class Meta:
        permissions = [
            ("can_view_proscons", "Can view pros and cons"),
            ("can_add_proscons", "Can add pros and cons"),
            ("can_edit_proscons", "Can edit pros and cons"),
            ("can_delete_proscons", "Can delete pros and cons"),
        ]

    def __str__(self):
        return f"{self.cei} - {self.cip}"
    


#====================================================================================
class IsnpDType(models.Model):
    id = models.AutoField(primary_key=True)
    inspdtype = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True, null=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='insptype_created_by', null=True, blank=True)
    updated_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='insptype_updated_by', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.inspdtype

    class Meta:
        permissions = [
            ("can_view_inspdtype", "Can view inspection type"),
            ("can_add_inspdtype", "Can add inspection type"),
            ("can_edit_inspdtype", "Can edit inspection type"),
            ("can_delete_inspdtype", "Can delete inspection type"),
        ]


#====================================================================================
class tpsts(models.Model):
    id = models.AutoField(primary_key=True)
    tpsts = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True, null=True)
    weigth = models.DecimalField(max_digits=5, decimal_places=2, default=0.00, verbose_name="Weight (%)")
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tpsts_created_by', null=True, blank=True)
    updated_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tpsts_updated_by', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.tpsts} ({self.weigth}%)"

    class Meta:
        permissions = [
            ("can_view_tpsts", "Can view test pack status"),
            ("can_add_tpsts", "Can add test pack status"),
            ("can_edit_tpsts", "Can edit test pack status"),
            ("can_delete_tpsts", "Can delete test pack status"),
        ]

#====================================================================================
class jt_category(models.Model):
    id = models.AutoField(primary_key=True)
    jtcategory = models.CharField(max_length=30, unique=True)
    description = models.TextField(blank=True, null=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='jtcategory_created_by', null=True, blank=True)
    updated_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='jtcategory_updated_by', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.jtcategory

    class Meta:
        permissions = [
            ("can_view_jtcategory", "Can view joint type category"),
            ("can_add_jtcategory", "Can add joint type category"),
            ("can_edit_jtcategory", "Can edit joint type category"),
            ("can_delete_jtcategory", "Can delete joint type category"),
        ]
#====================================================================================