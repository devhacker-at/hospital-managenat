from django.db import models
from django.contrib.auth.models import AbstractUser


# ─── 1. USER ──────────────────────────────────────────────────
class User(AbstractUser):
    ROLE_CHOICES = (
        ('admin',   'Admin'),
        ('patient', 'Patient'),
    )
    phone   = models.CharField(max_length=15, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    role    = models.CharField(max_length=10, choices=ROLE_CHOICES, default='patient')

    def __str__(self):
        return f"{self.username} ({self.role})"

    def is_admin(self):
        return self.role == 'admin' or self.is_superuser


# ─── 2. DEPARTMENT ────────────────────────────────────────────
class Department(models.Model):
    department_name = models.CharField(max_length=100)
    description     = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.department_name


# ─── 3. DOCTOR ────────────────────────────────────────────────
class Doctor(models.Model):
    STATUS_CHOICES = (
        ('Active',   'Active'),
        ('Inactive', 'Inactive'),
    )
    doctor_name      = models.CharField(max_length=100)
    department       = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True)
    qualification    = models.CharField(max_length=100)
    experience_years = models.IntegerField(default=0)
    phone            = models.CharField(max_length=15, blank=True, null=True)
    email            = models.EmailField(blank=True, null=True)
    consultation_fee = models.DecimalField(max_digits=8, decimal_places=2)
    available_days   = models.CharField(max_length=100, blank=True, null=True,
                                        help_text="Example: Mon-Fri or Mon, Wed, Fri")
    profile_photo    = models.ImageField(upload_to='doctors/', blank=True, null=True)
    status           = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Active')

    def __str__(self):
        return f"Dr. {self.doctor_name} — {self.department}"


# ─── 4. PATIENT PROFILE ───────────────────────────────────────
class PatientProfile(models.Model):
    GENDER_CHOICES = (
        ('Male',   'Male'),
        ('Female', 'Female'),
        ('Other',  'Other'),
    )
    BLOOD_GROUP_CHOICES = (
        ('A+', 'A+'), ('A-', 'A-'),
        ('B+', 'B+'), ('B-', 'B-'),
        ('O+', 'O+'), ('O-', 'O-'),
        ('AB+', 'AB+'), ('AB-', 'AB-'),
    )
    user            = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    age             = models.IntegerField(blank=True, null=True)
    gender          = models.CharField(max_length=10, choices=GENDER_CHOICES, blank=True, null=True)
    blood_group     = models.CharField(max_length=5, choices=BLOOD_GROUP_CHOICES, blank=True, null=True)
    address         = models.TextField(blank=True, null=True)
    medical_history = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"Profile of {self.user.username}"


# ─── 5. APPOINTMENT ───────────────────────────────────────────
class Appointment(models.Model):
    STATUS_CHOICES = (
        ('Pending',   'Pending'),
        ('Approved',  'Approved'),
        ('Rejected',  'Rejected'),
        ('Completed', 'Completed'),
        ('Cancelled', 'Cancelled'),
    )
    patient          = models.ForeignKey(PatientProfile, on_delete=models.CASCADE,
                                         related_name='appointments')
    doctor           = models.ForeignKey(Doctor, on_delete=models.CASCADE,
                                         related_name='appointments')
    appointment_date = models.DateField()
    appointment_time = models.TimeField()
    reason           = models.TextField()
    status           = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    booked_at        = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.patient.user.username} → Dr.{self.doctor.doctor_name} on {self.appointment_date}"


# ─── 6. PRESCRIPTION ──────────────────────────────────────────
class Prescription(models.Model):
    appointment = models.OneToOneField(Appointment, on_delete=models.CASCADE,
                                       related_name='prescription')
    diagnosis   = models.TextField()
    medicines   = models.TextField()
    notes       = models.TextField(blank=True, null=True)
    created_at  = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Prescription for {self.appointment}"


# ─── 7. MEDICAL RECORD ────────────────────────────────────────
class MedicalRecord(models.Model):
    patient    = models.ForeignKey(PatientProfile, on_delete=models.CASCADE,
                                   related_name='medical_records')
    title      = models.CharField(max_length=150)
    details    = models.TextField()
    recorded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} — {self.patient.user.username}"