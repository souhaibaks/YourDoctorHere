"""
appointments/forms.py
=====================
AppointmentForm, MedicalNoteForm, AppointmentStatusForm

Demonstrates:
- forms.ModelForm with clean() validation
- Preventing double-booking via ORM queries
- Dynamic querysets based on context
"""

from django import forms
from django.utils import timezone
from .models import Appointment, MedicalNote


class BootstrapMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            css = widget.attrs.get('class', '')
            if isinstance(widget, forms.CheckboxInput):
                widget.attrs['class'] = f'{css} form-check-input'.strip()
            elif isinstance(widget, forms.Select):
                widget.attrs['class'] = f'{css} form-select'.strip()
            else:
                widget.attrs['class'] = f'{css} form-control'.strip()


# ─── Appointment Booking Form ──────────────────────────────────────────────────
class AppointmentForm(BootstrapMixin, forms.ModelForm):
    """
    ModelForm used by patients to book an appointment.
    Core constraints:
      - Appointment date must be in the future
      - No double-booking for the same doctor/date/time slot
    """

    class Meta:
        model  = Appointment
        fields = ['appointment_date', 'start_time', 'end_time', 'reason']
        widgets = {
            'appointment_date': forms.DateInput(attrs={'type': 'date'}),
            'start_time':       forms.TimeInput(attrs={'type': 'time'}),
            'end_time':         forms.TimeInput(attrs={'type': 'time'}),
            'reason':           forms.Textarea(attrs={'rows': 4,
                                                      'placeholder': 'Describe your symptoms or reason for visit...'}),
        }
        labels = {
            'appointment_date': 'Date',
            'start_time':       'From',
            'end_time':         'Until',
            'reason':           'Reason for Visit',
        }

    def __init__(self, *args, doctor=None, **kwargs):
        """Accept doctor as context for double-booking validation."""
        self.doctor = doctor
        super().__init__(*args, **kwargs)

    def clean_appointment_date(self):
        """Validate that the date is not in the past."""
        date = self.cleaned_data.get('appointment_date')
        if date and date < timezone.now().date():
            raise forms.ValidationError("Appointment date cannot be in the past.")
        return date

    def clean(self):
        """
        Cross-field validation:
        1. start_time < end_time
        2. Prevent double-booking (same doctor, date, overlapping time)
        """
        cleaned    = super().clean()
        date       = cleaned.get('appointment_date')
        start_time = cleaned.get('start_time')
        end_time   = cleaned.get('end_time')

        if start_time and end_time and start_time >= end_time:
            raise forms.ValidationError("Start time must be before end time.")

        # ── Double-booking guard ───────────────────────────────────────────────
        if self.doctor and date and start_time and end_time:
            conflict = Appointment.objects.filter(
                doctor=self.doctor,
                appointment_date=date,
                status__in=[Appointment.Status.REQUESTED, Appointment.Status.CONFIRMED],
                start_time__lt=end_time,
                end_time__gt=start_time,
            )
            # Exclude current instance when editing
            if self.instance and self.instance.pk:
                conflict = conflict.exclude(pk=self.instance.pk)

            if conflict.exists():
                raise forms.ValidationError(
                    "This time slot is already booked. Please choose another time."
                )

        return cleaned


# ─── Medical Note Form ─────────────────────────────────────────────────────────
class MedicalNoteForm(BootstrapMixin, forms.ModelForm):
    """
    ModelForm for doctors to add medical notes/prescriptions.
    Demonstrates: ModelForm, Textarea widgets, optional fields.
    """

    class Meta:
        model  = MedicalNote
        fields = ['diagnosis', 'prescription', 'instructions', 'follow_up']
        widgets = {
            'diagnosis':    forms.Textarea(attrs={'rows': 4,
                                                  'placeholder': 'Enter diagnosis...'}),
            'prescription': forms.Textarea(attrs={'rows': 4,
                                                  'placeholder': 'List medications and dosages...'}),
            'instructions': forms.Textarea(attrs={'rows': 3,
                                                  'placeholder': 'Post-visit instructions...'}),
            'follow_up':    forms.DateInput(attrs={'type': 'date'}),
        }

    def clean_follow_up(self):
        """Ensure follow-up date is in the future."""
        follow_up = self.cleaned_data.get('follow_up')
        if follow_up and follow_up < timezone.now().date():
            raise forms.ValidationError("Follow-up date must be in the future.")
        return follow_up


# ─── Appointment Status Form ───────────────────────────────────────────────────
class AppointmentStatusForm(BootstrapMixin, forms.ModelForm):
    """
    Minimal form used by doctors to update appointment status.
    """

    class Meta:
        model  = Appointment
        fields = ['status', 'doctor_notes']
        widgets = {
            'doctor_notes': forms.Textarea(attrs={'rows': 3}),
        }
