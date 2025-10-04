from django import forms
from .models import WeldProcess

class WeldProcessForm(forms.ModelForm):
    class Meta:
        model = WeldProcess
        fields = ['name', 'description']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter process name'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Enter process description'}),
        }
        labels = {
            'name': 'Process Name',
            'description': 'Process Description',
        }


from django import forms
from .models import pipematerial

class PipeMaterialForm(forms.ModelForm):
    class Meta:
        model = pipematerial
        fields = ['material', 'description']
        widgets = {
            'material': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter material name'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Enter material description'}),
        }
        labels = {
            'material': 'Material Name',
            'description': 'Material Description',
        }


#=====================================================================================
from django import forms
from .models import WelderInfo, Crinfo, Pjinfo

class WelderInfoForm(forms.ModelForm):
    class Meta:
        model = WelderInfo
        fields = ['crid', 'welderno', 'nameFL', 'qf_mats', 'qf_size', 'citizenid', 'attatch', 'wd_sts']  # ไม่มี 'pjno'
        widgets = {
            'crid': forms.Select(attrs={'class': 'form-control'}),
            'welderno': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter welder number'}),
            'nameFL': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter welder name'}),
            'qf_mats': forms.Select(attrs={'class': 'form-control'}),
            'qf_size': forms.TextInput(attrs={'class': 'form-control'}),
            'citizenid': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter citizen ID'}),
            'attatch': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'wd_sts': forms.Select(attrs={'class': 'form-control'}),
        }
        labels = {
            'crid': 'Contractor ID',
            'welderno': 'Welder Number',
            'nameFL': 'Welder Name',
            'qf_mats': 'Qualified Materials',
            'qf_size': 'Qualified Size',
            'citizenid': 'Citizen ID',
            'attatch': 'Attachment',
            'wd_sts': 'Welder Status',
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        project = kwargs.pop('project', None)  # เพิ่มบรรทัดนี้
        super().__init__(*args, **kwargs)
        if user and not user.is_superuser:
            qs = Crinfo.objects.filter(allowed_users=user)
        else:
            qs = Crinfo.objects.all()
        if project:
            qs = qs.filter(pjno=project)
        self.fields['crid'].queryset = qs
#=====================================================================================


from django import forms
from .models import JoTyinfo

class JoTyinfoForm(forms.ModelForm):
    class Meta:
        model = JoTyinfo
        fields = ['jointtype', 'description']
        widgets = {
            'jointtype': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter joint type'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Enter joint type description'}),
        }
        labels = {
            'jointtype': 'Joint Type',
            'description': 'Joint Type Description',
        }



    

from django import forms
from .models import MaterialsGrd

class MaterialsGrdForm(forms.ModelForm):
    class Meta:
        model = MaterialsGrd
        fields = ['matsgrade', 'description']
        widgets = {
            'matsgrade': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter material grade'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Enter material grade description'}),
        }
        labels = {
            'matsgrade': 'Material Grade',
            'description': 'Material Grade Description',
        }



from django import forms
from .models import WeldCons

class WeldConsForm(forms.ModelForm):
    class Meta:
        model = WeldCons
        fields = ['weldcons', 'description']
        widgets = {
            'weldcons': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter weld cons'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Enter weld cons description'}),
        }
        labels = {
            'weldcons': 'Weld Consumables',
            'description': 'Weld Consumables Description',
        }






from django import forms
from .models import Size

class SizeForm(forms.ModelForm):
    class Meta:
        model = Size
        fields = ['size', 'sch', 'wallthk', 'description']
        widgets = {
            'size': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter size'}),
            'sch': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter schedule'}),
            'wallthk': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Enter wall thickness'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Enter size description'}),
        }
        labels = {
            'size': 'Size',
            'sch': 'Schedule',
            'wallthk': 'Wall Thickness',
            'description': 'Size Description',
        }







from django import forms
from .models import Ndtmethod

class NdtmethodForm(forms.ModelForm):
    class Meta:
        model = Ndtmethod
        fields = ['ndtmethod', 'description']
        widgets = {
            'ndtmethod': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter NDT method'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Enter description', 'rows': 3}),
        }
        labels = {
            'ndtmethod': 'NDT Method',
            'description': 'Description',
        }




#=====================================================================================
from django import forms
from .models import ProsCons

class ProsConsForm(forms.ModelForm):
    class Meta:
        model = ProsCons
        fields = ['cei', 'cip', 'pei', 'remarks']
        widgets = {
            'cei': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Construction experience impact'}),
            'cip': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Construction Improved Present'}),
            'pei': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Project experience impact'}),
            'remarks': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Remarks'}),
        }
        labels = {
            'cei': 'Construction experience impact',
            'cip': 'Construction Improved Present',
            'pei': 'Project experience impact',
            'remarks': 'Remarks',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['cei'].required = True
        self.fields['cip'].required = True
        self.fields['pei'].required = True
        self.fields['remarks'].required = False



#======================================================================================
from django import forms
from .models import IsnpDType

class IsnpDTypeForm(forms.ModelForm):
    class Meta:
        model = IsnpDType
        fields = ['inspdtype', 'description']
        widgets = {
            'inspdtype': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter inspection type'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Enter inspection type description'}),
        }
        labels = {
            'inspdtype': 'Inspection Type',
            'description': 'Description',
        }

#======================================================================================
from .models import tpsts

class TpstsForm(forms.ModelForm):
    class Meta:
        model = tpsts
        fields = ['tpsts', 'weigth','description']
        widgets = {
            'tpsts': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter test pack status'}),
            'weigth': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Enter weight (%)'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Enter description'}),
        }
        labels = {
            'tpsts': 'Test Pack Status',
            'weigth': 'Weight (%)',
            'description': 'Description',
        }

#======================================================================================
from django import forms
from .models import jt_category

class JtCategoryForm(forms.ModelForm):
    class Meta:
        model = jt_category
        fields = ['jtcategory', 'description']
        widgets = {
            'jtcategory': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter joint category name'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Enter description (optional)'
            }),
        }

#======================================================================================