from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import (User, Department, Doctor, PatientProfile,
                     Appointment, Prescription, MedicalRecord)


# ─── USER ─────────────────────────────────────────────────────
@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display  = ('username', 'email', 'role', 'phone', 'is_active')
    list_filter   = ('role',)
    search_fields = ('username', 'email')
    fieldsets     = UserAdmin.fieldsets + (
        ('Extra Info', {'fields': ('role', 'phone', 'address')}),
    )


# ─── DEPARTMENT ───────────────────────────────────────────────
@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display  = ('department_name', 'description')
    search_fields = ('department_name',)


# ─── DOCTOR ───────────────────────────────────────────────────
@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display  = ('doctor_name', 'department', 'qualification',
                     'experience_years', 'consultation_fee', 'status')
    list_filter   = ('department', 'status')
    search_fields = ('doctor_name', 'email')


# ─── PATIENT PROFILE ──────────────────────────────────────────
@admin.register(PatientProfile)
class PatientProfileAdmin(admin.ModelAdmin):
    list_display  = ('user', 'age', 'gender', 'blood_group')
    search_fields = ('user__username',)


# ─── APPOINTMENT ──────────────────────────────────────────────
@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display  = ('patient', 'doctor', 'appointment_date',
                     'appointment_time', 'status', 'booked_at')
    list_filter   = ('status',)
    search_fields = ('patient__user__username', 'doctor__doctor_name')
    readonly_fields = ('booked_at',)


# ─── PRESCRIPTION ─────────────────────────────────────────────
@admin.register(Prescription)
class PrescriptionAdmin(admin.ModelAdmin):
    list_display  = ('appointment', 'created_at')
    search_fields = ('appointment__patient__user__username',)
    readonly_fields = ('created_at',)


# ─── MEDICAL RECORD ───────────────────────────────────────────
@admin.register(MedicalRecord)
class MedicalRecordAdmin(admin.ModelAdmin):
    list_display  = ('title', 'patient', 'recorded_by', 'created_at')
    search_fields = ('title', 'patient__user__username')
    readonly_fields = ('created_at',)