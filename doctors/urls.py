"""
doctors/urls.py – Doctor URL patterns
"""
from django.urls import path
from . import views

urlpatterns = [
    # Public
    path('',                       views.doctor_list,         name='home'),
    path('doctors/',               views.doctor_list,         name='doctor_list'),
    path('doctors/<int:pk>/',      views.doctor_detail,       name='doctor_detail'),

    # Doctor-side
    path('doctor/dashboard/',      views.doctor_dashboard,    name='doctor_dashboard'),
    path('doctor/setup/',          views.doctor_setup,        name='doctor_setup'),
    path('doctor/slots/',          views.manage_slots,        name='manage_slots'),
    path('doctor/slots/<int:slot_id>/delete/', views.delete_slot, name='delete_slot'),
    path('doctor/appointments/',   views.doctor_appointments, name='doctor_appointments'),
]
