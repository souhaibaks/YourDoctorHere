"""
doctors/views.py
================
FBVs for the doctor-facing and public-facing doctor pages.

ORM patterns demonstrated:
 - .filter(), .get(), .exclude(), .order_by()
 - .select_related(), .prefetch_related()
 - Q objects for multi-field search
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q

from .models import DoctorProfile, Specialty, WeeklySlot
from .forms  import DoctorProfileForm, WeeklySlotForm, DoctorSearchForm
from appointments.models import Appointment


# ─── Public: Doctor List (search + filter) ────────────────────────────────────
def doctor_list(request):
    """
    Public listing page. Patients can filter by specialty, city, and name.
    Demonstrates: Q objects, .filter(), .order_by(), .select_related()
    """
    form     = DoctorSearchForm(request.GET or None)
    doctors  = DoctorProfile.objects.filter(
        is_accepting_patients=True
    ).select_related('user', 'specialty').order_by('-rating')

    if form.is_valid():
        specialty = form.cleaned_data.get('specialty')
        city      = form.cleaned_data.get('city')
        name      = form.cleaned_data.get('name')

        if specialty:
            doctors = doctors.filter(specialty=specialty)

        if city:
            doctors = doctors.filter(city__icontains=city)

        if name:
            doctors = doctors.filter(
                Q(user__first_name__icontains=name) |
                Q(user__last_name__icontains=name)
            )

    specialties = Specialty.objects.all()

    context = {
        'doctors':     doctors,
        'form':        form,
        'specialties': specialties,
        'total':       doctors.count(),
    }
    return render(request, 'doctors/doctor_list.html', context)


# ─── Public: Doctor Detail ────────────────────────────────────────────────────
def doctor_detail(request, pk):
    """
    Public profile page for a single doctor.
    Shows bio, specialty, weekly availability, fee.
    """
    doctor = get_object_or_404(
        DoctorProfile.objects.select_related('user', 'specialty'),
        pk=pk
    )
    slots = doctor.weekly_slots.filter(is_active=True).order_by('day_of_week', 'start_time')

    context = {
        'doctor': doctor,
        'slots':  slots,
    }
    return render(request, 'doctors/doctor_detail.html', context)


# ─── Doctor: Dashboard ────────────────────────────────────────────────────────
@login_required
def doctor_dashboard(request):
    """
    Doctor's personal dashboard.
    Shows today's appointments + recent pending requests.
    """
    try:
        doctor = request.user.doctor_profile
    except DoctorProfile.DoesNotExist:
        messages.error(request, "You do not have a doctor profile yet.")
        return redirect('doctor_setup')

    from django.utils import timezone
    today = timezone.now().date()

    today_appts = Appointment.objects.filter(
        doctor=doctor,
        appointment_date=today,
    ).exclude(status=Appointment.Status.CANCELLED).select_related('patient').order_by('start_time')

    pending_appts = Appointment.objects.filter(
        doctor=doctor,
        status=Appointment.Status.REQUESTED,
    ).select_related('patient').order_by('appointment_date', 'start_time')

    upcoming_appts = Appointment.objects.filter(
        doctor=doctor,
        appointment_date__gt=today,
        status=Appointment.Status.CONFIRMED,
    ).select_related('patient').order_by('appointment_date', 'start_time')[:5]

    context = {
        'doctor':         doctor,
        'today_appts':    today_appts,
        'pending_appts':  pending_appts,
        'upcoming_appts': upcoming_appts,
        'today':          today,
    }
    return render(request, 'doctors/doctor_dashboard.html', context)


# ─── Doctor: Setup / Edit Profile ─────────────────────────────────────────────
@login_required
def doctor_setup(request):
    """Create or update the DoctorProfile for the logged-in user."""
    profile, created = DoctorProfile.objects.get_or_create(
        user=request.user,
        defaults={'license_number': f'LIC-{request.user.pk:06d}'},
    )

    if request.method == 'POST':
        form = DoctorProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Doctor profile updated successfully!")
            return redirect('doctor_dashboard')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = DoctorProfileForm(instance=profile)

    return render(request, 'doctors/doctor_setup.html', {'form': form, 'is_new': created})


# ─── Doctor: Manage Weekly Slots ──────────────────────────────────────────────
@login_required
def manage_slots(request):
    """
    Doctor can add / delete their recurring weekly availability slots.
    POST: create new WeeklySlot.
    GET:  list existing slots + empty form.
    """
    try:
        doctor = request.user.doctor_profile
    except DoctorProfile.DoesNotExist:
        messages.error(request, "Please complete your doctor profile first.")
        return redirect('doctor_setup')

    if request.method == 'POST':
        form = WeeklySlotForm(request.POST)
        if form.is_valid():
            slot        = form.save(commit=False)
            slot.doctor = doctor
            slot.save()
            messages.success(request, "Availability slot added.")
            return redirect('manage_slots')
        else:
            messages.error(request, "Please fix the errors below.")
    else:
        form = WeeklySlotForm()

    slots = doctor.weekly_slots.order_by('day_of_week', 'start_time')
    return render(request, 'doctors/manage_slots.html', {'form': form, 'slots': slots, 'doctor': doctor})


@login_required
def delete_slot(request, slot_id):
    """Delete a specific weekly slot (doctor only)."""
    try:
        doctor = request.user.doctor_profile
    except DoctorProfile.DoesNotExist:
        return redirect('doctor_setup')

    slot = get_object_or_404(WeeklySlot, pk=slot_id, doctor=doctor)
    slot.delete()
    messages.success(request, "Slot removed.")
    return redirect('manage_slots')


# ─── Doctor: View All Appointments ────────────────────────────────────────────
@login_required
def doctor_appointments(request):
    """Full appointment list for a doctor with status filter."""
    try:
        doctor = request.user.doctor_profile
    except DoctorProfile.DoesNotExist:
        return redirect('doctor_setup')

    status_filter = request.GET.get('status', '')
    appts = Appointment.objects.filter(doctor=doctor).select_related('patient').order_by('-appointment_date')

    if status_filter:
        appts = appts.filter(status=status_filter)

    context = {
        'appointments':   appts,
        'status_filter':  status_filter,
        'status_choices': Appointment.Status.choices,
    }
    return render(request, 'doctors/doctor_appointments.html', context)
