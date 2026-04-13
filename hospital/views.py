from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import (RegisterForm, LoginForm, PatientProfileForm,
                    DepartmentForm, DoctorForm, AppointmentForm,
                    PrescriptionForm, MedicalRecordForm)
from .models import (User, Department, Doctor, PatientProfile,
                     Appointment, Prescription, MedicalRecord)


# ─── REGISTER ─────────────────────────────────────────────────
def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    form = RegisterForm()
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.role = 'patient'
            user.save()
            # auto create patient profile
            PatientProfile.objects.create(user=user)
            messages.success(request, 'Account created! Please login.')
            return redirect('login')
    return render(request, 'hospital/register.html', {'form': form})


# ─── LOGIN ────────────────────────────────────────────────────
def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    form = LoginForm()
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user     = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                if user.is_admin():
                    return redirect('admin_dashboard')
                else:
                    return redirect('home')
            else:
                messages.error(request, 'Invalid username or password.')
    return render(request, 'hospital/login.html', {'form': form})


# ─── LOGOUT ───────────────────────────────────────────────────
def logout_view(request):
    logout(request)
    return redirect('login')


# ─── HOME (patient) ───────────────────────────────────────────
@login_required
def home_view(request):
    if request.user.is_admin():
        return redirect('admin_dashboard')
    departments = Department.objects.all()
    doctors     = Doctor.objects.filter(status='Active')
    dept_id     = request.GET.get('department')
    if dept_id:
        doctors = doctors.filter(department_id=dept_id)
    return render(request, 'hospital/home.html', {
        'doctors'    : doctors,
        'departments': departments,
    })


# ─── ADMIN DASHBOARD ──────────────────────────────────────────
@login_required
def admin_dashboard_view(request):
    if not request.user.is_admin():
        return redirect('home')
    total_doctors      = Doctor.objects.count()
    total_patients     = PatientProfile.objects.count()
    total_appointments = Appointment.objects.count()
    pending_appointments = Appointment.objects.filter(status='Pending').count()
    recent_appointments  = Appointment.objects.order_by('-booked_at')[:5]
    return render(request, 'hospital/admin_dashboard.html', {
        'total_doctors'       : total_doctors,
        'total_patients'      : total_patients,
        'total_appointments'  : total_appointments,
        'pending_appointments': pending_appointments,
        'recent_appointments' : recent_appointments,
    })
# ─── DOCTOR DETAIL ────────────────────────────────────────────
@login_required
def doctor_detail_view(request, pk):
    doctor = get_object_or_404(Doctor, pk=pk)
    return render(request, 'hospital/doctor_detail.html', {
        'doctor': doctor,
    })


# ─── BOOK APPOINTMENT ─────────────────────────────────────────
@login_required
def book_appointment_view(request, pk):
    doctor  = get_object_or_404(Doctor, pk=pk)
    profile = get_object_or_404(PatientProfile, user=request.user)

    if request.method == 'POST':
        appointment_date = request.POST.get('appointment_date')
        appointment_time = request.POST.get('appointment_time')
        reason           = request.POST.get('reason')

        if appointment_date and appointment_time and reason:
            Appointment.objects.create(
                patient          = profile,
                doctor           = doctor,
                appointment_date = appointment_date,
                appointment_time = appointment_time,
                reason           = reason,
                status           = 'Pending',
            )
            messages.success(request,
                f'Appointment booked with Dr. {doctor.doctor_name}!')
            return redirect('my_appointments')
        else:
            messages.error(request, 'Please fill all fields.')

    return render(request, 'hospital/book_appointment.html', {
        'doctor': doctor,
    })

# ─── MY APPOINTMENTS ──────────────────────────────────────────
@login_required
def my_appointments_view(request):
    profile      = get_object_or_404(PatientProfile, user=request.user)
    appointments = Appointment.objects.filter(
        patient=profile).order_by('-booked_at')
    return render(request, 'hospital/my_appointments.html', {
        'appointments': appointments,
    })


# ─── CANCEL APPOINTMENT ───────────────────────────────────────
@login_required
def cancel_appointment_view(request, pk):
    profile     = get_object_or_404(PatientProfile, user=request.user)
    appointment = get_object_or_404(Appointment, pk=pk, patient=profile)
    if appointment.status == 'Pending':
        appointment.status = 'Cancelled'
        appointment.save()
        messages.success(request, 'Appointment cancelled successfully.')
    else:
        messages.error(request, 'Only pending appointments can be cancelled.')
    return redirect('my_appointments')


# ─── MY PROFILE ───────────────────────────────────────────────
@login_required
def my_profile_view(request):
    profile = get_object_or_404(PatientProfile, user=request.user)
    form    = PatientProfileForm(instance=profile)
    if request.method == 'POST':
        form = PatientProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('my_profile')
    return render(request, 'hospital/my_profile.html', {
        'form'   : form,
        'profile': profile,
    })


# ─── MY PRESCRIPTIONS ─────────────────────────────────────────
@login_required
def my_prescriptions_view(request):
    profile      = get_object_or_404(PatientProfile, user=request.user)
    appointments = Appointment.objects.filter(
        patient=profile,
        status='Completed'
    ).order_by('-booked_at')
    return render(request, 'hospital/my_prescriptions.html', {
        'appointments': appointments,
    })


# ─── ADMIN: MANAGE DEPARTMENTS ────────────────────────────────
@login_required
def admin_departments_view(request):
    if not request.user.is_admin():
        return redirect('home')
    departments = Department.objects.all()
    form        = DepartmentForm()
    if request.method == 'POST':
        form = DepartmentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Department added successfully!')
            return redirect('admin_departments')
    return render(request, 'hospital/admin_departments.html', {
        'departments': departments,
        'form'       : form,
    })


@login_required
def admin_edit_department_view(request, pk):
    if not request.user.is_admin():
        return redirect('home')
    department = get_object_or_404(Department, pk=pk)
    form       = DepartmentForm(instance=department)
    if request.method == 'POST':
        form = DepartmentForm(request.POST, instance=department)
        if form.is_valid():
            form.save()
            messages.success(request, 'Department updated!')
            return redirect('admin_departments')
    return render(request, 'hospital/admin_department_form.html', {
        'form': form, 'title': 'Edit Department'
    })


@login_required
def admin_delete_department_view(request, pk):
    if not request.user.is_admin():
        return redirect('home')
    department = get_object_or_404(Department, pk=pk)
    department.delete()
    messages.success(request, 'Department deleted.')
    return redirect('admin_departments')


# ─── ADMIN: MANAGE DOCTORS ────────────────────────────────────
@login_required
def admin_doctors_view(request):
    if not request.user.is_admin():
        return redirect('home')
    doctors = Doctor.objects.all().order_by('doctor_name')
    return render(request, 'hospital/admin_doctors.html', {
        'doctors': doctors
    })


@login_required
def admin_add_doctor_view(request):
    if not request.user.is_admin():
        return redirect('home')
    form = DoctorForm()
    if request.method == 'POST':
        form = DoctorForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Doctor added successfully!')
            return redirect('admin_doctors')
    return render(request, 'hospital/admin_doctor_form.html', {
        'form': form, 'title': 'Add Doctor'
    })


@login_required
def admin_edit_doctor_view(request, pk):
    if not request.user.is_admin():
        return redirect('home')
    doctor = get_object_or_404(Doctor, pk=pk)
    form   = DoctorForm(instance=doctor)
    if request.method == 'POST':
        form = DoctorForm(request.POST, request.FILES, instance=doctor)
        if form.is_valid():
            form.save()
            messages.success(request, 'Doctor updated successfully!')
            return redirect('admin_doctors')
    return render(request, 'hospital/admin_doctor_form.html', {
        'form': form, 'title': 'Edit Doctor'
    })


@login_required
def admin_delete_doctor_view(request, pk):
    if not request.user.is_admin():
        return redirect('home')
    doctor = get_object_or_404(Doctor, pk=pk)
    doctor.delete()
    messages.success(request, 'Doctor deleted.')
    return redirect('admin_doctors')


# ─── ADMIN: MANAGE APPOINTMENTS ───────────────────────────────
@login_required
def admin_appointments_view(request):
    if not request.user.is_admin():
        return redirect('home')
    appointments = Appointment.objects.all().order_by('-booked_at')
    return render(request, 'hospital/admin_appointments.html', {
        'appointments': appointments
    })


@login_required
def admin_appointment_detail_view(request, pk):
    if not request.user.is_admin():
        return redirect('home')
    appointment = get_object_or_404(Appointment, pk=pk)
    prescription = None
    try:
        prescription = appointment.prescription
    except:
        pass
    pform = PrescriptionForm()
    if request.method == 'POST':
        action = request.POST.get('action')
        # ── Update Status ──
        if action == 'update_status':
            status = request.POST.get('status')
            appointment.status = status
            appointment.save()
            messages.success(request,
                f'Appointment status updated to {status}.')
            return redirect('admin_appointment_detail', pk=pk)
        # ── Add Prescription ──
        elif action == 'add_prescription':
            pform = PrescriptionForm(request.POST)
            if pform.is_valid():
                p = pform.save(commit=False)
                p.appointment = appointment
                p.save()
                appointment.status = 'Completed'
                appointment.save()
                messages.success(request,
                    'Prescription added & appointment marked completed!')
                return redirect('admin_appointment_detail', pk=pk)
    return render(request, 'hospital/admin_appointment_detail.html', {
        'appointment' : appointment,
        'prescription': prescription,
        'pform'       : pform,
    })


# ─── ADMIN: MANAGE PATIENTS ───────────────────────────────────
@login_required
def admin_patients_view(request):
    if not request.user.is_admin():
        return redirect('home')
    patients = PatientProfile.objects.all().order_by('-id')
    return render(request, 'hospital/admin_patients.html', {
        'patients': patients
    })


@login_required
def admin_patient_detail_view(request, pk):
    if not request.user.is_admin():
        return redirect('home')
    patient      = get_object_or_404(PatientProfile, pk=pk)
    appointments = Appointment.objects.filter(patient=patient).order_by('-booked_at')
    records      = MedicalRecord.objects.filter(patient=patient).order_by('-created_at')
    rform        = MedicalRecordForm()
    if request.method == 'POST':
        rform = MedicalRecordForm(request.POST)
        if rform.is_valid():
            record = rform.save(commit=False)
            record.patient     = patient
            record.recorded_by = request.user
            record.save()
            messages.success(request, 'Medical record added!')
            return redirect('admin_patient_detail', pk=pk)
    return render(request, 'hospital/admin_patient_detail.html', {
        'patient'     : patient,
        'appointments': appointments,
        'records'     : records,
        'rform'       : rform,
    })


# ─── ADMIN: MANAGE USERS ──────────────────────────────────────
@login_required
def admin_users_view(request):
    if not request.user.is_admin():
        return redirect('home')
    users = User.objects.all().order_by('-date_joined')
    return render(request, 'hospital/admin_users.html', {'users': users})


@login_required
def admin_toggle_user_view(request, pk):
    if not request.user.is_admin():
        return redirect('home')
    user = get_object_or_404(User, pk=pk)
    if user != request.user:
        user.is_active = not user.is_active
        user.save()
        status = 'activated' if user.is_active else 'deactivated'
        messages.success(request, f'User "{user.username}" {status}.')
    return redirect('admin_users')