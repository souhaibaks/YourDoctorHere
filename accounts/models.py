"""
accounts/models.py
==================
UserProfile – extends Django's built-in User with a OneToOneField.
Demonstrates: OneToOneField, CharField, ImageField, TextChoices.
"""

from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):
    """
    Extends the default Django User model using a OneToOne relationship.
    This is the standard pattern taught in Django courses (Module 2).
    """

    ROLE_CHOICES = [
        ('patient', 'Patient'),
        ('doctor',  'Doctor'),
    ]

    # ── OneToOne relationship with built-in User ──────────────────────────────
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile',
    )

    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default='patient',
    )

    phone = models.CharField(max_length=20, blank=True)

    date_of_birth = models.DateField(null=True, blank=True)

    city = models.CharField(max_length=100, blank=True)

    address = models.TextField(blank=True)

    profile_picture = models.ImageField(
        upload_to='profiles/',
        null=True,
        blank=True,
    )

    bio = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'User Profile'
        verbose_name_plural = 'User Profiles'

    def __str__(self):
        return f"{self.user.get_full_name()} ({self.role})"

    def is_doctor(self):
        return self.role == 'doctor'

    def is_patient(self):
        return self.role == 'patient'
