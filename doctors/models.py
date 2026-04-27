"""
doctors/models.py
=================
Specialty, DoctorProfile, WeeklySlot

Demonstrates:
- ForeignKey relationships
- DecimalField, IntegerField, TimeField
- IntegerChoices for days of week
- ORM relationships via related_name
"""

from django.db import models
from django.contrib.auth.models import User
from accounts.models import UserProfile


class Specialty(models.Model):
    """
    Medical specialty (e.g. Cardiology, Pediatrics).
    Simple lookup/reference model.
    """
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, blank=True, help_text="Bootstrap icon class e.g. bi-heart-pulse")

    class Meta:
        verbose_name_plural = 'Specialties'
        ordering = ['name']

    def __str__(self):
        return self.name


class DoctorProfile(models.Model):
    """
    Extended profile for doctors.
    ForeignKey → User (one doctor per user account).
    ForeignKey → Specialty.
    """

    # ── ForeignKey: a doctor belongs to one User ──────────────────────────────
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='doctor_profile',
    )

    # ── ForeignKey: a doctor has one primary specialty ────────────────────────
    specialty = models.ForeignKey(
        Specialty,
        on_delete=models.SET_NULL,
        null=True,
        related_name='doctors',
    )

    license_number   = models.CharField(max_length=50, unique=True)
    years_experience = models.PositiveIntegerField(default=0)
    consultation_fee = models.DecimalField(max_digits=8, decimal_places=2, default=0.00)

    city    = models.CharField(max_length=100, blank=True)
    address = models.TextField(blank=True)

    bio     = models.TextField(blank=True)

    is_verified = models.BooleanField(default=False)
    is_accepting_patients = models.BooleanField(default=True)

    rating = models.DecimalField(max_digits=3, decimal_places=2, default=0.00)

    profile_picture = models.ImageField(
        upload_to='doctors/',
        null=True,
        blank=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-rating', 'user__last_name']

    def __str__(self):
        return f"Dr. {self.user.get_full_name()} – {self.specialty}"

    def get_full_name(self):
        return f"Dr. {self.user.get_full_name()}"

    def available_slots(self):
        """Return all active weekly slots for this doctor."""
        return self.weekly_slots.filter(is_active=True).order_by('day_of_week', 'start_time')


class WeeklySlot(models.Model):
    """
    Recurring weekly availability slot for a doctor.
    E.g. "Every Monday 09:00–10:00".

    Demonstrates: ForeignKey, IntegerChoices, TimeField, BooleanField.
    """

    class DayOfWeek(models.IntegerChoices):
        MONDAY    = 0, 'Monday'
        TUESDAY   = 1, 'Tuesday'
        WEDNESDAY = 2, 'Wednesday'
        THURSDAY  = 3, 'Thursday'
        FRIDAY    = 4, 'Friday'
        SATURDAY  = 5, 'Saturday'
        SUNDAY    = 6, 'Sunday'

    # ── ForeignKey: slot belongs to one doctor ────────────────────────────────
    doctor = models.ForeignKey(
        DoctorProfile,
        on_delete=models.CASCADE,
        related_name='weekly_slots',
    )

    day_of_week = models.IntegerField(choices=DayOfWeek.choices)
    start_time  = models.TimeField()
    end_time    = models.TimeField()
    is_active   = models.BooleanField(default=True)

    class Meta:
        ordering = ['day_of_week', 'start_time']
        unique_together = ['doctor', 'day_of_week', 'start_time']

    def __str__(self):
        return (
            f"{self.doctor.get_full_name()} – "
            f"{self.get_day_of_week_display()} "
            f"{self.start_time.strftime('%H:%M')}–{self.end_time.strftime('%H:%M')}"
        )

    def duration_minutes(self):
        """Returns slot duration in minutes."""
        from datetime import datetime, date
        start = datetime.combine(date.today(), self.start_time)
        end   = datetime.combine(date.today(), self.end_time)
        return int((end - start).total_seconds() / 60)
