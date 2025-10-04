from django import forms
from .models import Pjinfo

class PjinfoForm(forms.ModelForm):
    class Meta:
        model = Pjinfo
        fields = '__all__'  # ใช้ทุกฟิลด์ในโมเดล
        exclude = ['status']  # ซ่อนฟิลด์ status จากฟอร์ม
        widgets = {
            'pjname': forms.TextInput(attrs={'class': 'form-control'}),
            'pjno': forms.TextInput(attrs={'class': 'form-control'}),
            'client': forms.TextInput(attrs={'class': 'form-control'}),
            'start_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'finish_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'created_by': forms.TextInput(attrs={'class': 'form-control', 'readonly': 'readonly'}),
            'created_at': forms.DateInput(attrs={'class': 'form-control', 'type': 'date', 'readonly': 'readonly'}),
            'updated_by': forms.TextInput(attrs={'class': 'form-control', 'readonly': 'readonly'}),
            'updated_at': forms.DateInput(attrs={'class': 'form-control', 'type': 'date', 'readonly': 'readonly'}),
            'approved_by': forms.TextInput(attrs={'class': 'form-control', 'readonly': 'readonly'}),
            'approved_at': forms.DateInput(attrs={'class': 'form-control', 'type': 'date', 'readonly': 'readonly'}),
            'rejected_by': forms.TextInput(attrs={'class': 'form-control', 'readonly': 'readonly'}),
            'rejected_at': forms.DateInput(attrs={'class': 'form-control', 'type': 'date', 'readonly': 'readonly'}),
        }




#===========================================================================================================
