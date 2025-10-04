from django.db import models
from pjms.models import Pjinfo
from django.contrib.auth.models import User
from django.contrib.auth.models import Group
class Crinfo(models.Model):
    STATUS_CHOICES = [
        ('pending', 'pending'),
        ('approved', 'approved'),
        ('rejected', 'rejected'),
    ]
    pjno = models.ForeignKey(Pjinfo, on_delete=models.CASCADE)  # ดึงข้อมูล pjno จาก Pjinfo
    sub_con_no = models.CharField(max_length=50, unique=True)
    sub_con_name = models.CharField(max_length=255)
    location = models.CharField(max_length=255)
    po_no = models.CharField(max_length=100,unique=True)
    cr_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)  # ผู้ใช้ที่เกี่ยวข้อง
   
    created_by = models.ForeignKey(User, related_name='created_crinfo', on_delete=models.SET_NULL, null=True, blank=True)
    updated_by = models.ForeignKey(User, related_name='updated_crinfo', on_delete=models.SET_NULL, null=True, blank=True)
    approved_by = models.ForeignKey(User, related_name='approved_crinfo', on_delete=models.SET_NULL, null=True, blank=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    rejected_by = models.ForeignKey(User, related_name='rejected_crinfo', on_delete=models.SET_NULL, null=True, blank=True)
    rejected_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    allowed_groups = models.ManyToManyField(Group, blank=True)
    allowed_users = models.ManyToManyField(User, blank=True, related_name='allowed_crinfo')  # ฟิลด์สำหรับผู้ใช้ที่ได้รับอนุญาต
    class Meta:
        permissions = [
            ("can_view_crinfo", "Can view contractor information"),
            ("can_add_crinfo", "Can add contractor information"),
            ("can_edit_crinfo", "Can edit contractor information"),
            ("can_delete_crinfo", "Can delete contractor information"),
            ("can_approve_crinfo", "Can approve contractor information"),
        ]

    def __str__(self):
        return f"{self.sub_con_no} - {self.sub_con_name}"