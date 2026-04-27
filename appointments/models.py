"""
appointments/models.py
======================
Appointment, MedicalNote

Demonstrates:
- ForeignKey (Doctor, Patient)
- TextChoices for status lifecycle
- DateField, TimeField, DateTimeField
- QuerySet filtering patterns
"""

from django.db import models
from django.contrib.auth.models import User
from doctors.models import DoctorProfile, WeeklySlot


class Appointment(models.Model):
    """
    Core booking model.
    Lifecycle: Requested → Confirmed → Completed / Cancelled

    Demonstrates:
    - Multiple ForeignKeys
    - TextChoices status enum
    - DateField + TimeField combination
    """

    class Status(models.TextChoices):
        REQUESTED  = 'requested',  'Requested'
        CONFIRMED  = 'confirmed',  'Confirmed'
        COMPLETED  = 'completed',  'Completed'
        CANCELLED  = 'cancelled',  'Cancelled'

    # ── Relationships ─────────────────────────────────────────────────────────
    doctor = models.ForeignKey(
        DoctorProfile,
        on_delete=models.CASCADE,
        related_name='appointments',
    )
    patient = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='appointments',
    )

    # ── Slot reference (optional) ──────────────────────────────────────────────
    slot = models.ForeignKey(
        WeeklySlot,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='appointments',
    )

    # ── Date & Time ───────────────────────────────────────────────────────────
    appointment_date = models.DateField()
    start_time       = models.TimeField()
    end_time         = models.TimeField()

    # ── Status lifecycle ──────────────────────────────────────────────────────
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.REQUESTED,
    )

    # ── Financial ─────────────────────────────────────────────────────────────
    fee = models.DecimalField(max_digits=8, decimal_places=2, default=0.00)

    # ── Patient notes (reason for visit) ─────────────────────────────────────
    reason = models.TextField(blank=True, help_text="Reason for visit (patient)")

    # ── Doctor notes ─────────────────────────────────────────────────────────
    doctor_notes = models.TextField(blank=True)

    # ── Timestamps ────────────────────────────────────────────────────────────
    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-appointment_date', '-start_time']

    def __str__(self):
        return (
            f"Appt #{self.pk} – {self.doctor.get_full_name()} "
            f"& {self.patient.get_full_name()} "
            f"on {self.appointment_date}"
        )

    # ── Status helpers ────────────────────────────────────────────────────────
    def is_requested(self):  return self.status == self.Status.REQUESTED
    def is_confirmed(self):  return self.status == self.Status.CONFIRMED
    def is_completed(self):  return self.status == self.Status.COMPLETED
    def is_cancelled(self):  return self.status == self.Status.CANCELLED

    def can_be_cancelled(self):
        return self.status in [self.Status.REQUESTED, self.Status.CONFIRMED]

    def status_badge_class(self):
        """Returns Bootstrap badge color based on status."""
        mapping = {
            'requested': 'warning',
            'confirmed': 'primary',
            'completed': 'success',
            'cancelled': 'danger',
        }
        return mapping.get(self.status, 'secondary')


class MedicalNote(models.Model):
    """
    Doctor's notes/prescription attached to a completed appointment.
    ForeignKey → Appointment (many notes can belong to one appointment).
    """

    appointment = models.ForeignKey(
        Appointment,
        on_delete=models.CASCADE,
        related_name='medical_notes',
    )

    # The doctor who wrote the note (from appointment.doctor.user)
    written_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='medical_notes_written',
    )

    diagnosis    = models.TextField()
    prescription = models.TextField(blank=True)
    instructions = models.TextField(blank=True)
    follow_up    = models.DateField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Note for Appt #{self.appointment.pk} by {self.written_by.get_full_name()}"
