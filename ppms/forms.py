
from django import forms
from .models import Dwginfo, SpoolInfo
from pjms.models import Pjinfo
from crms.models import Crinfo

class DwginfoForm(forms.ModelForm):
    class Meta:
        model = Dwginfo
        fields = '__all__'
        widgets = {
            'pjno': forms.Select(attrs={'class': 'form-control'}),
            'ctr': forms.Select(attrs={'class': 'form-control'}),
            'dwgno': forms.TextInput(attrs={'class': 'form-control'}),
            'areaUnit': forms.TextInput(attrs={'class': 'form-control'}),
            'pidNo': forms.TextInput(attrs={'class': 'form-control'}),
            'lineno': forms.TextInput(attrs={'class': 'form-control'}),
            'lineclass': forms.TextInput(attrs={'class': 'form-control'}),
            'shtno': forms.TextInput(attrs={'class': 'form-control'}),
            'revno': forms.TextInput(attrs={'class': 'form-control'}),
            'insu_type': forms.TextInput(attrs={'class': 'form-control'}),
            'test_media': forms.TextInput(attrs={'class': 'form-control'}),
            'test_prs': forms.TextInput(attrs={'class': 'form-control'}),
            'fluid': forms.TextInput(attrs={'class': 'form-control'}),
            'paintcode': forms.TextInput(attrs={'class': 'form-control'}),
            'linetype': forms.Select(attrs={'class': 'form-control'}),
            'str_catg': forms.TextInput(attrs={'class': 'form-control'}),
            'calc_no': forms.TextInput(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'user': forms.TextInput(attrs={'class': 'form-control', 'readonly': True}),
        }

    def __init__(self, *args, **kwargs):
        # รับ user parameter เพื่อจำกัดสิทธิ์
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        if user and not user.is_superuser:
            # กรองเฉพาะโครงการที่ user มีสิทธิ์เข้าถึง
            self.fields['pjno'].queryset = Pjinfo.objects.filter(
                status='approved',
                allowed_users=user
            )
            # กรอง contractors ที่ user มีสิทธิ์เข้าถึง
            self.fields['ctr'].queryset = user.allowed_crinfo.filter(cr_status='approved')
        else:
            # กรองเฉพาะโครงการที่มีสถานะ approved
            self.fields['pjno'].queryset = Pjinfo.objects.filter(status='approved')
            # กรอง ctr เฉพาะที่ approved (ใช้ cr_status)
            self.fields['ctr'].queryset = Crinfo.objects.filter(cr_status='approved')


#==============================================================================================================
 

from django import forms
from .models import SpoolInfo

class SpoolInfoForm(forms.ModelForm):
    class Meta:
        model = SpoolInfo
        fields = ['dwgno', 'tpno','spoolno']
        widgets = {
            'dwgno': forms.Select(attrs={'class': 'form-control', 'id': 'id_dwgno'}),
            'tpno': forms.TextInput(attrs={'class': 'form-control'}),
            'spoolno': forms.TextInput(attrs={'class': 'form-control'}),
        }
        labels = {
            'dwgno': 'Drawing No',
            'tpno': 'TP No',
            'spoolno': 'Spool No',
        }

   






from django import forms
from .models import JointInfo, Dwginfo, SpoolInfo
from spms.models import Size

class JointInfoForm(forms.ModelForm):

    class Meta:
        model = JointInfo
        fields = [
            'dwgno', 'spoolno', 'jointno', 'jointtype', 'weld_location',
            'mats', 'matsgrade', 'wps_no', 'weldprocess', 'jt_category', 'size', 'sch', 'wallthk'
        ]
        widgets = {
            'dwgno': forms.Select(attrs={'class': 'form-control', 'id': 'id_dwgno'}),
            'spoolno': forms.Select(attrs={'class': 'form-control'}),
            'jointno': forms.TextInput(attrs={'class': 'form-control'}),
            'jointtype': forms.Select(attrs={'class': 'form-control'}),
            'weld_location': forms.Select(attrs={'class': 'form-control'}),
            'mats': forms.Select(attrs={'class': 'form-control'}),
            'matsgrade': forms.Select(attrs={'class': 'form-control'}),
            'wps_no': forms.TextInput(attrs={'class': 'form-control', 'id': 'id_wps_no'}),
            'weldprocess': forms.Select(attrs={'class': 'form-control'}),
            'jt_category': forms.Select(attrs={'class': 'form-control'}),
            'size': forms.NumberInput(attrs={'class': 'form-control'}),
            'sch': forms.TextInput(attrs={'type': 'text'}),
            'wallthk': forms.NumberInput(attrs={'class': 'form-control'}),
        }
        labels = {
            'dwgno': 'Drawing No',
            'spoolno': 'Spool No',
            'jointno': 'Joint No',
            'jointtype': 'Joint Type',
            'weld_location': 'Weld Location',
            'mats': 'Material',
            'matsgrade': 'Material Grade',
            'wps_no': 'WPS No',
            'weldprocess': 'Welding Process',
            'jt_category': 'Joint Category',
            'size': 'Size',
            'sch': 'Schedule',
            'wallthk': 'Wall Thickness'
        }

    def __init__(self, *args, **kwargs):
        dwgno = kwargs.pop('dwgno', None)  # รับ dwgno จาก view ถ้ามี
        super().__init__(*args, **kwargs)

        # กรอง dwgno ให้แสดงเฉพาะรายการที่มีใน SpoolInfo
        dwgno_ids = SpoolInfo.objects.values_list('dwgno', flat=True).distinct()
        self.fields['dwgno'].queryset = Dwginfo.objects.filter(id__in=dwgno_ids)

        # กรอง spoolno ที่ยังไม่ได้ถูกใช้ใน JointInfo
        used_spools = JointInfo.objects.values_list('spoolno', flat=True)
        if dwgno:
            self.fields['spoolno'].queryset = SpoolInfo.objects.filter(dwgno=dwgno).exclude(id__in=used_spools)
        else:
            self.fields['spoolno'].queryset = SpoolInfo.objects.exclude(id__in=used_spools)

    def clean(self):
        cleaned_data = super().clean()
        size = cleaned_data.get('size')
        sch = cleaned_data.get('sch')

        # ตรวจสอบว่า size และ sch มีค่า
        if size and sch:
            size_obj = Size.objects.filter(size=size, sch=sch).first()
            if not size_obj:
                raise forms.ValidationError("The selected size and schedule combination is invalid.")
            cleaned_data['wallthk'] = size_obj.wallthk  # ตั้งค่า wallthk อัตโนมัติ
        else:
            raise forms.ValidationError("Both size and schedule must be selected.")

        return cleaned_data
    


 


from django import forms
from .models import FitupInfo, Dwginfo

import datetime

class FitupInfoForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        project_id = kwargs.pop('project_id', None)
        super().__init__(*args, **kwargs)
        if project_id:
            self.fields['dwgno'].queryset = Dwginfo.objects.filter(pjno_id=project_id)
        # ตั้งค่า default fitup_date เป็นวันปัจจุบันถ้ายังไม่มีค่า
        if not self.instance.pk or not self.instance.fitup_date:
            self.fields['fitup_date'].initial = datetime.date.today()
        # ตั้งค่า default fitup_sts เป็นวันปัจจุบันถ้ายังไม่มีค่า
        if not self.instance.pk or not self.instance.fitup_sts:
            self.fields['fitup_sts'].initial = datetime.date.today()
    

    class Meta:
        model = FitupInfo
        fields = ['dwgno', 'spoolno', 'jointno', 'mh1', 'mh2', 'fitup_date', 'fitup_sts']
        widgets = {
            'dwgno': forms.Select(attrs={'class': 'form-control'}),
            'spoolno': forms.Select(attrs={'class': 'form-control'}),
            'jointno': forms.Select(attrs={'class': 'form-control'}),
            'mh1': forms.TextInput(attrs={'class': 'form-control'}),
            'mh2': forms.TextInput(attrs={'class': 'form-control'}),
            'fitup_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'fitup_sts': forms.Select(attrs={'class': 'form-control'}),
        }


from django import forms
from .models import WeldInfo, Dwginfo, SpoolInfo, JointInfo
from spms.models import WelderInfo

class WeldInfoForm(forms.ModelForm):
    class Meta:
        model = WeldInfo
        fields = [
            'dwgno', 'spoolno', 'jointno',
            'welder_no1', 'deg_of_weld1',
            'welder_no2', 'deg_of_weld2',
            'welder_no3', 'deg_of_weld3',
            'welder_no4', 'deg_of_weld4',
            'welding_date', 'welding_VTdate', 'weld_sts'
        ]
        widgets = {
            'dwgno': forms.Select(attrs={'class': 'form-control'}),
            'spoolno': forms.Select(attrs={'class': 'form-control'}),
            'jointno': forms.Select(attrs={'class': 'form-control'}),
            'welder_no1': forms.Select(attrs={'class': 'form-control'}),
            'deg_of_weld1': forms.Select(attrs={'class': 'form-control'}),
            'welder_no2': forms.Select(attrs={'class': 'form-control'}),
            'deg_of_weld2': forms.Select(attrs={'class': 'form-control'}),
            'welder_no3': forms.Select(attrs={'class': 'form-control'}),
            'deg_of_weld3': forms.Select(attrs={'class': 'form-control'}),
            'welder_no4': forms.Select(attrs={'class': 'form-control'}),
            'deg_of_weld4': forms.Select(attrs={'class': 'form-control'}),
            'welding_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'welding_VTdate': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'weld_sts': forms.Select(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        project = kwargs.pop('project', None)
        contractor = kwargs.pop('contractor', None)
        super().__init__(*args, **kwargs)
        self.fields['dwgno'].queryset = Dwginfo.objects.all()
        self.fields['spoolno'].queryset = SpoolInfo.objects.all()
        self.fields['jointno'].queryset = JointInfo.objects.all()

        # กรอง welder ตาม project/contractor และ wd_sts='approved'
        welder_qs = WelderInfo.objects.filter(wd_sts='approved')
        if project is not None:
            welder_qs = welder_qs.filter(crid__pjno=project)
        if contractor is not None:
            welder_qs = welder_qs.filter(crid=contractor)
        self.fields['welder_no1'].queryset = welder_qs
        self.fields['welder_no2'].queryset = welder_qs
        self.fields['welder_no3'].queryset = welder_qs
        self.fields['welder_no4'].queryset = welder_qs


#----------------------------------------------------
from django import forms
from .models import Ndtinfo

class NdtinfoForm(forms.ModelForm):
    class Meta:
        model = Ndtinfo
        fields = ['dwgno', 'spoolno', 'jointno', 'welder_no1','deg_of_weld1','welder_no2','deg_of_weld2','welder_no3','deg_of_weld3','welder_no4','deg_of_weld4', 'ndt_method','ph_detail','ph_ndt_sts', 'ndt_result','jnt_cond', 'ndt_date','ndt_rq_sts','wd_pur','ndt_addpurpose']
        widgets = {
            'dwgno': forms.Select(attrs={'class': 'form-select'}),
            'spoolno': forms.Select(attrs={'class': 'form-select'}),
            'jointno': forms.Select(attrs={'class': 'form-select'}),
            'welder_no1': forms.Select(attrs={'class': 'form-select'}),
            'deg_of_weld1': forms.Select(attrs={'class': 'form-select'}),
            'welder_no2': forms.Select(attrs={'class': 'form-select'}),
            'deg_of_weld2': forms.Select(attrs={'class': 'form-select'}),
            'welder_no3': forms.Select(attrs={'class': 'form-select'}),
            'deg_of_weld3': forms.Select(attrs={'class': 'form-select'}),
            'welder_no4': forms.Select(attrs={'class': 'form-select'}),
            'deg_of_weld4': forms.Select(attrs={'class': 'form-select'}),
            'ndt_method': forms.Select(attrs={'class': 'form-select'}),
            'ndt_result': forms.Select(attrs={'class': 'form-select'}),
            'jnt_cond': forms.Select(attrs={'class': 'form-select'}),
            'ph_detail': forms.TextInput(attrs={'class': 'form-control'}),
            'ph_ndt_sts': forms.Select(attrs={'class': 'form-select'}),
            'ndt_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'ndt_rq_sts': forms.Select(attrs={'class': 'form-select'}),
            'wd_pur': forms.Select(attrs={'class': 'form-control'}),
            'ndt_addpurpose': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            if not self.instance.pk or not self.instance.ndt_date:
                self.fields['ndt_date'].initial = datetime.date.today()
    # ...existing code...



#----------------------------------------------------

from django import forms
from .models import NdtRepinfo, Ndtinfo

class NdtRepinfoForm(forms.ModelForm):
    ndt_result = forms.ChoiceField(
        choices=Ndtinfo.ndt_sts_choices,
        widget=forms.Select(attrs={
            'class': 'form-select',
            'id': 'id_ndt_result'
        })
    )

    class Meta:
        model = NdtRepinfo
        fields = [
            'ndt_no',
            'ndt_result',
            'report_no',
            'tot_film',
            'tot_accpt',
            'tot_reject',
            'report_date',
            'report_file'
        ]
        exclude = ['tot_reject']

        widgets = {
            'ndt_no': forms.Select(attrs={
                'class': 'form-select',
                'disabled': True
            }),
            'report_no': forms.TextInput(attrs={
                'class': 'form-control',
                'id': 'id_report_no'  # เปลี่ยน id ให้ตรงกับ JS
            }),
            'tot_film': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0',
                'id': 'id_tot_film'
            }),
            'tot_accpt': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0',
                'id': 'id_tot_accpt'
            }),
            'tot_reject': forms.NumberInput(attrs={
                'class': 'form-control',
                'readonly': True
            }),
            'report_date': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-control'
            }),
            'report_file': forms.ClearableFileInput(attrs={
                'class': 'form-control'
            })
        }

        labels = {
            'ndt_no': 'NDT No',
            'ndt_result': 'NDT Result',
            'report_no': 'Report No',
            'tot_film': 'Total Film',
            'tot_accpt': 'Total Accept',
            'tot_reject': 'Total Reject',
            'report_date': 'Report Date',
            'report_file': 'Report File'
        }

    def clean(self):
        cleaned_data = super().clean()
        tot_film = cleaned_data.get('tot_film')
        tot_accpt = cleaned_data.get('tot_accpt')
        ndt_no = cleaned_data.get('ndt_no')
        report_no = cleaned_data.get('report_no')
        ndt_result = cleaned_data.get('ndt_result')

        # Validate RT method requirements
        ndt_method_val = ''
        if ndt_no:
            # รองรับทั้ง object และ string
            if hasattr(ndt_no, 'ndt_method'):
                if hasattr(ndt_no.ndt_method, 'ndtmethod'):
                    ndt_method_val = ndt_no.ndt_method.ndtmethod
                else:
                    ndt_method_val = str(ndt_no.ndt_method)
            else:
                ndt_method_val = str(ndt_no)

        if ndt_method_val.upper() in ['RT', 'RT-BF', 'RT-AF', 'RT-SR']:
            if tot_film is None:
                self.add_error('tot_film', 'Total films is required for RT method')
            if tot_accpt is None:
                self.add_error('tot_accpt', 'Accepted films is required for RT method')
            if tot_film is not None and tot_accpt is not None and tot_accpt > tot_film:
                raise forms.ValidationError(
                    'Number of accepted films cannot be greater than total films'
                )

        # Validate Report No and NDT Result combination
        if report_no and ndt_result == 'Pending':
            self.add_error('ndt_result', 'Cannot save with Pending status when Report No is entered')

        # Calculate tot_reject
        if tot_film is not None and tot_accpt is not None:
            cleaned_data['tot_reject'] = tot_film - tot_accpt

        return cleaned_data

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Add required indicator to labels
        for field in self.fields:
            if self.fields[field].required:
                self.fields[field].label = f"{self.fields[field].label} *"
    # ตั้งค่า default วันที่ปัจจุบันถ้ายังไม่มีค่า
        if not self.instance.pk or not self.instance.report_date:
            self.fields['report_date'].initial = datetime.date.today()


class NdtRepinfoUpdateForm(forms.ModelForm):
    class Meta:
        model = NdtRepinfo
        fields = ['ndt_no', 'report_no', 'tot_film', 'tot_accpt', 'report_date', 'report_file']
        widgets = {
            'ndt_no': forms.Select(attrs={'class': 'form-select'}),
            'report_no': forms.TextInput(attrs={'class': 'form-control', 'id': 'id_report_no'}),
            'tot_film': forms.NumberInput(attrs={'class': 'form-control', 'id': 'id_tot_film'}),
            'tot_accpt': forms.NumberInput(attrs={'class': 'form-control', 'id': 'id_tot_accpt'}),
            'report_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'report_file': forms.ClearableFileInput(attrs={'class': 'form-control'})
        }
        labels = {
            'ndt_no': 'NDT No',
            'report_no': 'Report No',
            'tot_film': 'Total Film',
            'tot_accpt': 'Total Accept',
            'report_date': 'Report Date',
            'report_file': 'Report File'
        }



#----------------------------------------------------

from django import forms
from .models import insrqinfo, Dwginfo

class InsrqinfoForm(forms.ModelForm):
    def clean_lineclass(self):
        lineclass = self.cleaned_data.get('lineclass')
        allowed_queryset = self.fields['lineclass'].queryset
        # Django จะ raise ValidationError เองถ้าไม่อยู่ใน queryset แต่ข้อความจะเป็นอังกฤษ
        # ดังนั้นเปลี่ยนข้อความ error เป็นไทย
        if lineclass and not allowed_queryset.filter(pk=lineclass.pk).exists():
            raise forms.ValidationError('This is not a Lineclass you are authorized to select. Please choose again.')
        return lineclass

    def _post_clean(self):
        super()._post_clean()
        # เปลี่ยน error message ของ choices ให้เป็นไทย
        if 'lineclass' in self.errors:
            for i, err in enumerate(self.errors['lineclass']):
                if 'Select a valid choice' in err:
                    self.errors['lineclass'][i] = 'This is not a Lineclass you are authorized to select. Please choose again.'
    class Meta:
        model = insrqinfo
        fields = ['lineclass', 'ndt_method', 'percent', 'insrq_no', 'wps_no', 'refer_doc', 'insp_atta']
        widgets = {
            'lineclass': forms.Select(attrs={'class': 'form-select'}),
            'ndt_method': forms.Select(attrs={'class': 'form-select'}),
            'percent': forms.NumberInput(attrs={'class': 'form-control'}),
            'insrq_no': forms.TextInput(attrs={'class': 'form-control'}),
            'wps_no': forms.TextInput(attrs={'class': 'form-control'}),
            'refer_doc': forms.ClearableFileInput(attrs={
                'class': 'form-control',
                'accept': '.pdf,.doc,.docx,.xls,.xlsx,.jpg,.jpeg,.png'
            }),
            'insp_atta': forms.ClearableFileInput(attrs={
                'class': 'form-control',
                'accept': '.pdf,.doc,.docx,.xls,.xlsx,.jpg,.jpeg,.png'
            }),
        }
        labels = {
            'lineclass': 'Line Class',
            'ndt_method': 'NDT Method',
            'percent': 'Percent',
            'insrq_no': 'Inspection Request No',
            'wps_no': 'WPS No',
            'refer_doc': 'Reference Document',
            'insp_atta': 'Inspection Attachment'
        }

    def __init__(self, *args, **kwargs):
        allowed_lineclasses = kwargs.pop('allowed_lineclasses', None)
        selected_project = kwargs.pop('selected_project', None)
        selected_contractor = kwargs.pop('selected_contractor', None)
        super().__init__(*args, **kwargs)
        # กรอง queryset ของ Dwginfo ให้เหลือเฉพาะที่ตรงกับ project และ contractor
        if selected_project and selected_contractor:
            self.fields['lineclass'].queryset = Dwginfo.objects.filter(pjno=selected_project, ctr=selected_contractor)
        elif allowed_lineclasses is not None:
            self.fields['lineclass'].queryset = Dwginfo.objects.filter(lineclass__in=allowed_lineclasses)
        # else: default queryset
#=============================================================================================================
#-------------------------------------------------------
from django import forms
from .models import qrsp 

class QrSpForm(forms.ModelForm): 
    class Meta:
        model = qrsp
        fields = ['spoolno','sp_sts','paint_sts','sp_location', 'latitude', 'longitude', 'location_history']
        widgets = {
            'spoolno': forms.Select(attrs={'class': 'form-select'}),  # ทำให้ spoolno เป็น disabled
            'sp_sts': forms.Select(attrs={'class': 'form-select'}),
            'paint_sts': forms.Select(attrs={'class': 'form-select'}),
            'sp_location': forms.Select(attrs={'class': 'form-select'}),
            'latitude': forms.TextInput(attrs={'type': 'hidden'}),
            'longitude': forms.TextInput(attrs={'type': 'hidden'}),
            'location_history': forms.TextInput(attrs={'type': 'hidden'}),
        }
        labels = {
            'spoolno': 'Drawing Details',  # ปรับ label ให้ตรงกับฟิลด์
            'sp_sts': 'Spool Status',
            'paint_sts': 'Paint Status',
            'sp_location': 'Spool Location',
            'latitude': 'Latitude',
            'longitude': 'Longitude',
            'location_history': 'Location History'
        }

    def __init__(self, *args, **kwargs):
        dwgno = kwargs.pop('dwgno', None)
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        from .models import SpoolInfo
        from crms.models import Crinfo
        # Filter SpoolInfo by dwgno and contractor permission
        spools = SpoolInfo.objects.all()
        if dwgno is not None:
            spools = spools.filter(dwgno=dwgno)
        if user and not user.is_superuser:
            allowed_contractors = Crinfo.objects.filter(allowed_users=user)
            spools = spools.filter(dwgno__ctr__in=allowed_contractors)
        self.fields['spoolno'].queryset = spools
#-------------------------------------------------------

from django import forms
from .models import DwgFconInfo

class DwgFconInfoForm(forms.ModelForm):
    class Meta:
        model = DwgFconInfo
        fields = ['dwgno', 'file']
        widgets = {
            'dwgno': forms.Select(attrs={'class': 'form-select'}),
            'file': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }
        labels = {
            'dwgno': 'Drawing No',
            'file': 'File'
        }




    def __init__(self, *args, **kwargs):
        allowed_dwginfo = kwargs.pop('allowed_dwginfo', None)
        super().__init__(*args, **kwargs)
        if allowed_dwginfo is not None:
            self.fields['dwgno'].queryset = allowed_dwginfo
        # else: default queryset
#============================================================================================================
from django import forms
from .models import InspDoc
import datetime

class InspDocForm(forms.ModelForm):
    class Meta:
        model = InspDoc
        exclude = ['user']
        fields = ['insp_no','insp_type', 'insp_file', 'insp_date', 'user']
        widgets = {
            'insp_no': forms.TextInput(attrs={'class': 'form-control'}),
            'insp_type': forms.Select(attrs={'class': 'form-select'}),
            'insp_file': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'insp_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'user': forms.TextInput(attrs={'class': 'form-control', 'readonly': True}),
        }
        labels = {
            'insp_no': 'Inspection No',
            'insp_type': 'Inspection Type',
            'insp_file': 'Inspection File',
            'insp_date': 'Inspection Date',
            'user': 'User'
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # ถ้าเป็นการสร้างใหม่ (ไม่มี instance) ให้ใส่วันที่วันนี้เป็นค่าเริ่มต้น
        if not self.instance.pk:
            self.fields['insp_date'].initial = datetime.date.today()
#==============================================================================================================
from django import forms
from django.utils import timezone
from .models import TpdocInfo, SpoolInfo
class TpdocInfoForm(forms.ModelForm):
    tpdoc_no = forms.ModelChoiceField(
        queryset=SpoolInfo.objects.select_related('dwgno').all(),
        widget=forms.Select(attrs={'class': 'form-control'}),
        label='TP Document No'
    )

    class Meta: 
        model = TpdocInfo
        fields = ['tpdoc_no', 'tpdoc_file', 'tpdoc_date']
        widgets = {
            'tpdoc_file': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'tpdoc_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        }
        labels = {
            'tpdoc_file': 'TP Document File',
            'tpdoc_date': 'TP Document Date',
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        # Group SpoolInfo by Drawing No (dwgno) และ tpno ไม่ซ้ำ
        grouped = {}
        seen_tpnos = set()
        for spool in SpoolInfo.objects.select_related('dwgno').all():
            if not spool.tpno or spool.tpno in seen_tpnos:
                continue  # ข้าม tpno ที่ซ้ำหรือว่าง
            seen_tpnos.add(spool.tpno)
            group_label = f"{spool.dwgno.dwgno} - {spool.dwgno.pjno.pjname}" if spool.dwgno and spool.dwgno.pjno else str(spool.dwgno)
            grouped.setdefault(group_label, []).append((spool.id, spool.tpno))
        self.fields['tpdoc_no'].choices = [
            (group, choices) for group, choices in grouped.items()
        ]
        self.fields['tpdoc_date'].initial = timezone.now().date()

#===============================================================================================================


from django import forms
from .models import InspRequireDwg, Dwginfo, Ndtmethod

class InspRequireDwgForm(forms.ModelForm):
    class Meta:
        model = InspRequireDwg
        fields = [
            'dwgno',
            'ndt_method',
            'percent',
            'inspectio_no',
            'wps_no',
            'paint_system',
            # 'created_by',  # ไม่ต้องแสดงในฟอร์ม
            # 'updated_by',  # ไม่ต้องแสดงในฟอร์ม
            # 'user',        # ไม่ต้องแสดงในฟอร์ม
        ]
        widgets = {
            'dwgno': forms.Select(attrs={'class': 'form-select'}),
            'ndt_method': forms.Select(attrs={'class': 'form-select'}),
            'percent': forms.TextInput(attrs={'class': 'form-control'}),
            'inspectio_no': forms.TextInput(attrs={'class': 'form-control'}),
            'wps_no': forms.TextInput(attrs={'class': 'form-control'}),
            'paint_system': forms.TextInput(attrs={'class': 'form-control'}),
        }
        labels = {
            'dwgno': 'Drawing No',
            'ndt_method': 'NDT Method',
            'percent': 'Percent',
            'inspectio_no': 'Inspection Requirement No',
            'wps_no': 'WPS No',
            'paint_system': 'Paint System',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['dwgno'].queryset = Dwginfo.objects.all()
        self.fields['ndt_method'].queryset = Ndtmethod.objects.all()

#===============================================================================================================

# CRUD Form for TpstsInfo
from .models import TpstsInfo
from spms.models import tpsts
import datetime
from django.db.models import F
class TpstsInfoForm(forms.ModelForm): 
    class Meta:
        model = TpstsInfo
        fields = ['tpno', 'tpsts', 'tpatta', 'tpsts_date']
        widgets = {
            'tpno': forms.Select(attrs={'class': 'form-select'}),
            'tpsts': forms.Select(attrs={'class': 'form-select'}),
            'tpatta': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'tpsts_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        }
        labels = {
            'tpno': 'Test Pack No',
            'tpsts': 'Document Type',
            'tpatta': 'Attachment',
            'tpsts_date': 'Status Date',
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        SpoolInfo = self._meta.model._meta.get_field('tpno').related_model
        # กรอง SpoolInfo ตามสิทธิ์ contractor ของ user
        if user and not user.is_superuser:
            from crms.models import Crinfo
            allowed_contractors = Crinfo.objects.filter(allowed_users=user)
            spools = SpoolInfo.objects.filter(dwgno__ctr__in=allowed_contractors)
        else:
            spools = SpoolInfo.objects.all()
        # Filter tpno ให้ไม่ซ้ำ (compatible ทุก database)
        seen = set()
        unique_spools = []
        for spool in spools.order_by('tpno', 'id'):
            if spool.tpno and spool.tpno not in seen:
                seen.add(spool.tpno)
                unique_spools.append(spool.id)
        self.fields['tpno'].queryset = SpoolInfo.objects.filter(id__in=unique_spools)
        self.fields['tpno'].label_from_instance = lambda obj: str(obj.tpno)
        # Set initial date to today if not set
        if not self.instance.pk or not self.instance.tpsts_date:
            self.fields['tpsts_date'].initial = datetime.date.today()
#==================================================================================================
# forms.py
from django import forms
from .models import JcaInfo

class JcaInfoForm(forms.ModelForm):
    class Meta:
        model = JcaInfo
        fields = ['dwgno', 'spoolno','jca_no', 'jca_date', 'jca_sts']
        widgets = {
            'jca_date': forms.DateInput(attrs={'type': 'date'}),
            'dwgno': forms.Select(attrs={'class': 'form-select'}),
            'spoolno': forms.Select(attrs={'class': 'form-select'}),
            'jca_no': forms.TextInput(attrs={'class': 'form-control'}),
            'jca_sts': forms.Select(attrs={'class': 'form-select'}),

        }


#==================================================================================================
