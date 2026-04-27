from django.contrib import admin
from .models import Appointment, MedicalNote

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display  = ['pk', 'doctor', 'patient', 'appointment_date',
                     'start_time', 'status', 'fee']
    list_filter   = ['status', 'appointment_date']
    search_fields = ['doctor__user__last_name', 'patient__last_name']
    list_editable = ['status']
    date_hierarchy = 'appointment_date'

@admin.register(MedicalNote)
class MedicalNoteAdmin(admin.ModelAdmin):
    list_display  = ['appointment', 'written_by', 'created_at']
    search_fields = ['appointment__patient__last_name', 'diagnosis']
