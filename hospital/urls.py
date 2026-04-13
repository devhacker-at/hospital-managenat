from django.urls import path
from . import views

urlpatterns = [
    # ── Auth ──────────────────────────────────────────────────
    path('register/',               views.register_view,                name='register'),
    path('login/',                  views.login_view,                   name='login'),
    path('logout/',                 views.logout_view,                  name='logout'),

    # ── Patient ───────────────────────────────────────────────
    path('',                        views.home_view,                    name='home'),
    path('doctor/<int:pk>/',        views.doctor_detail_view,           name='doctor_detail'),
    path('book/<int:pk>/',          views.book_appointment_view,        name='book_appointment'),
    path('my-appointments/',        views.my_appointments_view,         name='my_appointments'),
    path('cancel/<int:pk>/',        views.cancel_appointment_view,      name='cancel_appointment'),
    path('my-profile/',             views.my_profile_view,              name='my_profile'),
    path('my-prescriptions/',       views.my_prescriptions_view,        name='my_prescriptions'),

    # ── Admin ─────────────────────────────────────────────────
    path('dashboard/',              views.admin_dashboard_view,         name='admin_dashboard'),

    # Departments
    path('dashboard/departments/',                      views.admin_departments_view,        name='admin_departments'),
    path('dashboard/departments/edit/<int:pk>/',        views.admin_edit_department_view,    name='admin_edit_department'),
    path('dashboard/departments/delete/<int:pk>/',      views.admin_delete_department_view,  name='admin_delete_department'),

    # Doctors
    path('dashboard/doctors/',                          views.admin_doctors_view,            name='admin_doctors'),
    path('dashboard/doctors/add/',                      views.admin_add_doctor_view,         name='admin_add_doctor'),
    path('dashboard/doctors/edit/<int:pk>/',            views.admin_edit_doctor_view,        name='admin_edit_doctor'),
    path('dashboard/doctors/delete/<int:pk>/',          views.admin_delete_doctor_view,      name='admin_delete_doctor'),

    # Appointments
    path('dashboard/appointments/',                     views.admin_appointments_view,       name='admin_appointments'),
    path('dashboard/appointments/<int:pk>/',            views.admin_appointment_detail_view, name='admin_appointment_detail'),

    # Patients
    path('dashboard/patients/',                         views.admin_patients_view,           name='admin_patients'),
    path('dashboard/patients/<int:pk>/',                views.admin_patient_detail_view,     name='admin_patient_detail'),

    # Users
    path('dashboard/users/',                            views.admin_users_view,              name='admin_users'),
    path('dashboard/users/toggle/<int:pk>/',            views.admin_toggle_user_view,        name='admin_toggle_user'),
]