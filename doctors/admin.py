from django.contrib import admin
from .models import Specialty, DoctorProfile, WeeklySlot

@admin.register(Specialty)
class SpecialtyAdmin(admin.ModelAdmin):
    list_display  = ['name', 'icon']
    search_fields = ['name']

@admin.register(DoctorProfile)
class DoctorProfileAdmin(admin.ModelAdmin):
    list_display  = ['get_full_name', 'specialty', 'city', 'consultation_fee',
                     'is_verified', 'is_accepting_patients', 'rating']
    list_filter   = ['specialty', 'is_verified', 'is_accepting_patients', 'city']
    search_fields = ['user__first_name', 'user__last_name', 'license_number']
    list_editable = ['is_verified', 'is_accepting_patients']

    def get_full_name(self, obj):
        return obj.get_full_name()
    get_full_name.short_description = 'Doctor'

@admin.register(WeeklySlot)
class WeeklySlotAdmin(admin.ModelAdmin):
    list_display = ['doctor', 'get_day_of_week_display', 'start_time', 'end_time', 'is_active']
    list_filter  = ['day_of_week', 'is_active']
