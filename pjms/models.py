from django.contrib.auth.models import User, Group
from django.contrib.auth.decorators import login_required, permission_required
from django.db import models

class Pjinfo(models.Model):
    STATUS_CHOICES = [
        ('pending', 'pending'),
        ('approved', 'approved'),
        ('rejected', 'rejected'), 
    ]
    id = models.AutoField(primary_key=True)
    pjname = models.CharField(max_length=255)
    pjno = models.CharField(max_length=50, unique=True)
    client = models.CharField(max_length=255)
    start_date = models.DateField()
    finish_date = models.DateField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    allowed_users = models.ManyToManyField(User, blank=True, related_name='allowed_projects')  # ฟิลด์สำหรับผู้ใช้ที่ได้รับอนุญาต
    created_by = models.ForeignKey(User, related_name='created_pjinfo', on_delete=models.SET_NULL, null=True, blank=True)
    updated_by = models.ForeignKey(User, related_name='updated_pjinfo', on_delete=models.SET_NULL, null=True, blank=True)
    approved_by = models.ForeignKey(User, related_name='approved_pjinfo', on_delete=models.SET_NULL, null=True, blank=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    rejected_by = models.ForeignKey(User, related_name='rejected_pjinfo', on_delete=models.SET_NULL, null=True, blank=True)
    rejected_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    allowed_users = models.ManyToManyField(User, blank=True)
    allowed_groups = models.ManyToManyField(Group, blank=True)
    class Meta:
        permissions = [
            ("can_approve_project", "Can approve project"),
            ("can_view_pjinfo", "Can view project information"),
            ("can_add_pjinfo", "Can add project information"),
            ("can_edit_pjinfo", "Can edit project information"),
            ("can_delete_pjinfo", "Can delete project information"),
        ]

    def __str__(self):
        return f"{self.pjno} - {self.pjname}"
    



#===========================================================================================================
