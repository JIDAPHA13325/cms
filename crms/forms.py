from django import forms
from .models import Crinfo
from pjms.models import Pjinfo
from django.db import models

class CrinfoForm(forms.ModelForm):

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)  # รองรับ user argument
        super().__init__(*args, **kwargs)
        # กรองเฉพาะโครงการที่มีสถานะ approved และ user มีสิทธิ์
        if self.user and not self.user.is_superuser:
            self.fields['pjno'].queryset = Pjinfo.objects.filter(
                status='approved'
            ).filter(
                models.Q(allowed_users=self.user) | models.Q(allowed_groups__in=self.user.groups.all())
            ).distinct()
        else:
            self.fields['pjno'].queryset = Pjinfo.objects.filter(status='approved')

    class Meta:
        model = Crinfo
        fields = ['pjno', 'sub_con_no', 'sub_con_name', 'location', 'po_no', 'cr_status']
        widgets = {
            'pjno': forms.Select(attrs={'class': 'form-control'}),
            'sub_con_no': forms.TextInput(attrs={'class': 'form-control'}),
            'sub_con_name': forms.TextInput(attrs={'class': 'form-control'}),
            'location': forms.TextInput(attrs={'class': 'form-control'}),
            'po_no': forms.TextInput(attrs={'class': 'form-control'}),
            'cr_status': forms.Select(attrs={'class': 'form-select'}),
        }
        labels = {
            'pjno': 'Project Number.',
            'sub_con_no': 'Subcontractor No.',
            'sub_con_name': 'Subcontractor Name',
            'location': 'Location',
            'po_no': 'PO No.',
            'cr_status': 'Contractor Status',
        }