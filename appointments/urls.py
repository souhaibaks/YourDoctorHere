"""
appointments/urls.py – Appointment URL patterns
"""
from django.urls import path
from . import views

urlpatterns = [
    # Patient
    path('book/<int:doctor_pk>/',             views.book_appointment,           name='book_appointment'),
    path('history/',                           views.patient_history,            name='patient_history'),
    path('<int:appt_pk>/cancel/',             views.cancel_appointment,         name='cancel_appointment'),
    path('<int:appt_pk>/view/',               views.patient_appointment_detail, name='patient_appointment_detail'),
    path('dashboard/',                         views.patient_dashboard,          name='patient_dashboard'),

    # Doctor
    path('manage/<int:appt_pk>/',             views.appointment_detail,         name='appointment_detail'),
]
