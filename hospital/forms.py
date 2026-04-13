from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, Department, Doctor, PatientProfile, Appointment, Prescription, MedicalRecord


# ─── REGISTER ─────────────────────────────────────────────────
class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    phone = forms.CharField(max_length=15, required=False)

    class Meta:
        model  = User
        fields = ['username', 'email', 'phone', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'


# ─── LOGIN ────────────────────────────────────────────────────
class LoginForm(forms.Form):
    username = forms.CharField(max_length=50)
    password = forms.CharField(widget=forms.PasswordInput)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'


# ─── PATIENT PROFILE FORM ─────────────────────────────────────
class PatientProfileForm(forms.ModelForm):
    class Meta:
        model  = PatientProfile
        fields = ['age', 'gender', 'blood_group', 'address', 'medical_history']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'


# ─── DEPARTMENT FORM (admin) ──────────────────────────────────
class DepartmentForm(forms.ModelForm):
    class Meta:
        model  = Department
        fields = ['department_name', 'description']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'


# ─── DOCTOR FORM (admin) ──────────────────────────────────────
class DoctorForm(forms.ModelForm):
    class Meta:
        model  = Doctor
        fields = ['doctor_name', 'department', 'qualification',
                  'experience_years', 'phone', 'email',
                  'consultation_fee', 'available_days',
                  'profile_photo', 'status']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'


# ─── APPOINTMENT FORM (patient) ───────────────────────────────
class AppointmentForm(forms.ModelForm):
    class Meta:
        model  = Appointment
        fields = ['doctor', 'appointment_date', 'appointment_time', 'reason']
        widgets = {
            'appointment_date': forms.DateInput(attrs={'type': 'date'}),
            'appointment_time': forms.TimeInput(attrs={'type': 'time'}),
            'reason'          : forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'
        # only show active doctors
        self.fields['doctor'].queryset = Doctor.objects.filter(status='Active')


# ─── PRESCRIPTION FORM (admin) ────────────────────────────────
class PrescriptionForm(forms.ModelForm):
    class Meta:
        model  = Prescription
        fields = ['diagnosis', 'medicines', 'notes']
        widgets = {
            'diagnosis': forms.Textarea(attrs={'rows': 3}),
            'medicines': forms.Textarea(attrs={'rows': 3}),
            'notes'    : forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'


# ─── MEDICAL RECORD FORM (admin) ──────────────────────────────
class MedicalRecordForm(forms.ModelForm):
    class Meta:
        model  = MedicalRecord
        fields = ['title', 'details']
        widgets = {
            'details': forms.Textarea(attrs={'rows': 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'