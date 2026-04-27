"""
appointments/views.py
=====================
FBVs for booking, managing, and reviewing appointments.

ORM patterns demonstrated:
 - .filter(), .get(), .order_by()
 - status lifecycle transitions
 - MedicalNote creation linked to Appointment
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone

from doctors.models import DoctorProfile
from .models import Appointment, MedicalNote
from .forms  import AppointmentForm, MedicalNoteForm, AppointmentStatusForm


# ─── Patient: Book Appointment ────────────────────────────────────────────────
@login_required
def book_appointment(request, doctor_pk):
    """
    Patients book an appointment with a specific doctor.
    Uses AppointmentForm with doctor context for double-booking checks.
    """
    doctor = get_object_or_404(
        DoctorProfile.objects.select_related('user', 'specialty'),
        pk=doctor_pk,
        is_accepting_patients=True,
    )

    if request.method == 'POST':
        form = AppointmentForm(request.POST, doctor=doctor)
        if form.is_valid():
            appt                  = form.save(commit=False)
            appt.doctor           = doctor
            appt.patient          = request.user
            appt.fee              = doctor.consultation_fee
            appt.status           = Appointment.Status.REQUESTED
            appt.save()
            messages.success(
                request,
                f"Appointment request sent to {doctor.get_full_name()}! "
                "You will be notified once confirmed."
            )
            return redirect('patient_history')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = AppointmentForm(doctor=doctor)

    slots = doctor.weekly_slots.filter(is_active=True).order_by('day_of_week', 'start_time')
    context = {
        'doctor': doctor,
        'form':   form,
        'slots':  slots,
    }
    return render(request, 'appointments/book_appointment.html', context)


# ─── Patient: Appointment History ─────────────────────────────────────────────
@login_required
def patient_history(request):
    """
    Patient sees all their past and upcoming appointments.
    ORM: .filter(), .select_related(), .order_by()
    """
    status_filter = request.GET.get('status', '')
    appts = Appointment.objects.filter(
        patient=request.user
    ).select_related('doctor', 'doctor__user', 'doctor__specialty').order_by('-appointment_date', '-start_time')

    if status_filter:
        appts = appts.filter(status=status_filter)

    # Split into upcoming vs past
    today    = timezone.now().date()
    upcoming = appts.filter(appointment_date__gte=today).exclude(status=Appointment.Status.CANCELLED)
    past     = appts.filter(appointment_date__lt=today) | appts.filter(status__in=[
        Appointment.Status.COMPLETED, Appointment.Status.CANCELLED
    ])

    context = {
        'upcoming':      upcoming,
        'past':          past.distinct().order_by('-appointment_date'),
        'status_filter': status_filter,
        'status_choices': Appointment.Status.choices,
        'today':         today,
    }
    return render(request, 'appointments/patient_history.html', context)


# ─── Patient: Cancel Appointment ──────────────────────────────────────────────
@login_required
def cancel_appointment(request, appt_pk):
    """Patient cancels their own appointment."""
    appt = get_object_or_404(Appointment, pk=appt_pk, patient=request.user)

    if not appt.can_be_cancelled():
        messages.error(request, "This appointment cannot be cancelled.")
        return redirect('patient_history')

    appt.status = Appointment.Status.CANCELLED
    appt.save()
    messages.success(request, "Appointment cancelled successfully.")
    return redirect('patient_history')


# ─── Doctor: Appointment Detail / Manage ──────────────────────────────────────
@login_required
def appointment_detail(request, appt_pk):
    """
    Doctor views appointment details and can:
    - Confirm or cancel it
    - Add / view medical notes
    """
    try:
        doctor = request.user.doctor_profile
    except Exception:
        messages.error(request, "Access denied.")
        return redirect('home')

    appt = get_object_or_404(
        Appointment.objects.select_related('patient', 'doctor'),
        pk=appt_pk,
        doctor=doctor,
    )
    notes = appt.medical_notes.all().order_by('-created_at')

    status_form = AppointmentStatusForm(instance=appt)
    note_form   = MedicalNoteForm()

    if request.method == 'POST':
        action = request.POST.get('action')

        # ── Update status ────────────────────────────────────────────────────
        if action == 'update_status':
            status_form = AppointmentStatusForm(request.POST, instance=appt)
            if status_form.is_valid():
                status_form.save()
                messages.success(request, "Appointment status updated.")
                return redirect('appointment_detail', appt_pk=appt.pk)

        # ── Add medical note ─────────────────────────────────────────────────
        elif action == 'add_note':
            note_form = MedicalNoteForm(request.POST)
            if note_form.is_valid():
                note              = note_form.save(commit=False)
                note.appointment  = appt
                note.written_by   = request.user
                note.save()
                # Auto-complete appointment when note is added
                if appt.status == Appointment.Status.CONFIRMED:
                    appt.status = Appointment.Status.COMPLETED
                    appt.save()
                messages.success(request, "Medical note saved. Appointment marked as completed.")
                return redirect('appointment_detail', appt_pk=appt.pk)

    context = {
        'appt':        appt,
        'notes':       notes,
        'status_form': status_form,
        'note_form':   note_form,
    }
    return render(request, 'appointments/appointment_detail.html', context)


# ─── Patient: Appointment Detail (read-only) ──────────────────────────────────
@login_required
def patient_appointment_detail(request, appt_pk):
    """Patient views their appointment details + medical notes."""
    appt = get_object_or_404(
        Appointment.objects.select_related('doctor', 'doctor__user', 'doctor__specialty'),
        pk=appt_pk,
        patient=request.user,
    )
    notes = appt.medical_notes.all().order_by('-created_at')
    return render(request, 'appointments/patient_appointment_detail.html', {
        'appt':  appt,
        'notes': notes,
    })


# ─── Patient Dashboard ─────────────────────────────────────────────────────────
@login_required
def patient_dashboard(request):
    """Patient overview dashboard."""
    today = timezone.now().date()
    upcoming = Appointment.objects.filter(
        patient=request.user,
        appointment_date__gte=today,
        status__in=[Appointment.Status.REQUESTED, Appointment.Status.CONFIRMED],
    ).select_related('doctor', 'doctor__user', 'doctor__specialty').order_by('appointment_date', 'start_time')[:5]

    recent = Appointment.objects.filter(
        patient=request.user,
        appointment_date__lt=today,
    ).select_related('doctor', 'doctor__user').order_by('-appointment_date')[:5]

    context = {
        'upcoming': upcoming,
        'recent':   recent,
        'today':    today,
    }
    return render(request, 'appointments/patient_dashboard.html', context)
