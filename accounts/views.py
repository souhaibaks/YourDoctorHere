"""
accounts/views.py
=================
Function-Based Views for:
 - register
 - login_view
 - logout_view
 - dashboard (redirects by role)
 - profile_edit

Demonstrates: FBV pattern, form processing, redirect, messages framework.
"""

from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User

from .forms import RegisterForm, LoginForm, UserProfileForm
from .models import UserProfile
from doctors.models import DoctorProfile, Specialty


# ─── Register ─────────────────────────────────────────────────────────────────
def register_view(request):
    """
    Registration view.
    POST: validate RegisterForm, create User + UserProfile.
    GET:  render empty form.
    """
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            # Create Django User
            user = User.objects.create_user(
                username   = form.cleaned_data['username'],
                email      = form.cleaned_data['email'],
                password   = form.cleaned_data['password1'],
                first_name = form.cleaned_data['first_name'],
                last_name  = form.cleaned_data['last_name'],
            )
            # Create linked UserProfile (OneToOne)
            UserProfile.objects.create(
                user=user,
                role=form.cleaned_data['role'],
            )
            # If doctor role, create an empty DoctorProfile stub
            if form.cleaned_data['role'] == 'doctor':
                specialty = Specialty.objects.first()  # Assign default
                DoctorProfile.objects.create(
                    user            = user,
                    specialty       = specialty,
                    license_number  = f'LIC-{user.pk:06d}',  # Placeholder
                )

            messages.success(request, f"Welcome, {user.first_name}! Your account has been created.")
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = RegisterForm()

    return render(request, 'accounts/register.html', {'form': form})


# ─── Login ────────────────────────────────────────────────────────────────────
def login_view(request):
    """
    Login view using Django's AuthenticationForm as base.
    """
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.first_name}!")
            return redirect(request.GET.get('next', 'dashboard'))
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = LoginForm()

    return render(request, 'accounts/login.html', {'form': form})


# ─── Logout ───────────────────────────────────────────────────────────────────
def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('home')


# ─── Dashboard ────────────────────────────────────────────────────────────────
@login_required
def dashboard(request):
    """
    Role-based dashboard.
    Redirects doctor → doctor dashboard, patient → patient dashboard.
    """
    try:
        profile = request.user.profile
        if profile.is_doctor():
            return redirect('doctor_dashboard')
        else:
            return redirect('patient_dashboard')
    except UserProfile.DoesNotExist:
        return redirect('doctor_list')


# ─── Profile Edit ─────────────────────────────────────────────────────────────
@login_required
def profile_edit(request):
    """Edit the logged-in user's profile."""
    profile, _ = UserProfile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully!")
            return redirect('profile_edit')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = UserProfileForm(instance=profile)

    return render(request, 'accounts/profile_edit.html', {'form': form})
