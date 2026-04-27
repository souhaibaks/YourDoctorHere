"""
doctors/management/commands/seed_data.py
=========================================
Management command to populate the database with realistic demo data.

Run with:  python manage.py seed_data

Creates:
  - 8 Medical Specialties
  - 1 Admin superuser  (admin / admin1234)
  - 4 Doctor accounts  (doctor1–4 / pass1234)
  - 3 Patient accounts (patient1–3 / pass1234)
  - Weekly slots for each doctor
  - Sample appointments (various statuses)
  - Medical notes on completed appointments
"""

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import date, time, timedelta
import random

from accounts.models import UserProfile
from doctors.models  import Specialty, DoctorProfile, WeeklySlot
from appointments.models import Appointment, MedicalNote


class Command(BaseCommand):
    help = 'Seed the database with demo data for YourDoctorHere'

    def handle(self, *args, **options):
        self.stdout.write(self.style.MIGRATE_HEADING('\n🌱  Seeding YourDoctorHere database…\n'))

        self._create_specialties()
        self._create_admin()
        doctors  = self._create_doctors()
        patients = self._create_patients()
        self._create_slots(doctors)
        self._create_appointments(doctors, patients)

        self.stdout.write(self.style.SUCCESS('\n✅  Seed complete! Login credentials:'))
        self.stdout.write('   Admin:    admin / admin1234')
        self.stdout.write('   Doctors:  doctor1–4 / pass1234')
        self.stdout.write('   Patients: patient1–3 / pass1234\n')

    # ─────────────────────────────────────────────────────────────────────────
    def _create_specialties(self):
        specialties = [
            ('Cardiology',       'Heart & cardiovascular diseases',    'bi-heart-pulse'),
            ('Pediatrics',       'Child health & development',          'bi-emoji-smile'),
            ('Dermatology',      'Skin, hair & nail conditions',        'bi-person'),
            ('Neurology',        'Brain & nervous system disorders',    'bi-activity'),
            ('Orthopedics',      'Bones, joints & musculoskeletal',     'bi-bandaid'),
            ('Psychiatry',       'Mental health & behavioral therapy',  'bi-brain'),
            ('General Practice', 'Primary care & preventive medicine',  'bi-clipboard2-pulse'),
            ('Ophthalmology',    'Eye & vision care',                   'bi-eye'),
        ]
        self.specialties = []
        for name, desc, icon in specialties:
            spec, created = Specialty.objects.get_or_create(
                name=name,
                defaults={'description': desc, 'icon': icon}
            )
            self.specialties.append(spec)
            if created:
                self.stdout.write(f'  ➕ Specialty: {name}')

    # ─────────────────────────────────────────────────────────────────────────
    def _create_admin(self):
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@yourdoctorhere.com', 'admin1234',
                                          first_name='Admin', last_name='User')
            self.stdout.write('  ➕ Superuser: admin')

    # ─────────────────────────────────────────────────────────────────────────
    def _create_doctors(self):
        doctor_data = [
            {
                'username': 'doctor1', 'first': 'Sarah',   'last': 'Johnson',
                'email': 'sarah.johnson@clinic.com',
                'specialty': 'Cardiology', 'city': 'New York',
                'exp': 12, 'fee': 150.00, 'rating': 4.8,
                'bio': 'Board-certified cardiologist with 12 years of experience treating complex heart conditions. Former fellow at Mayo Clinic.',
                'license': 'LIC-001234',
            },
            {
                'username': 'doctor2', 'first': 'Michael', 'last': 'Chen',
                'email': 'michael.chen@clinic.com',
                'specialty': 'Pediatrics', 'city': 'Los Angeles',
                'exp': 8, 'fee': 100.00, 'rating': 4.9,
                'bio': 'Dedicated pediatrician passionate about child wellness and development. Specialises in infant care and childhood immunisation.',
                'license': 'LIC-002345',
            },
            {
                'username': 'doctor3', 'first': 'Emma',    'last': 'Williams',
                'email': 'emma.williams@clinic.com',
                'specialty': 'Dermatology', 'city': 'Chicago',
                'exp': 6, 'fee': 120.00, 'rating': 4.7,
                'bio': 'Expert in medical and cosmetic dermatology. Treats acne, eczema, psoriasis, and skin cancers with the latest techniques.',
                'license': 'LIC-003456',
            },
            {
                'username': 'doctor4', 'first': 'James',   'last': 'Martinez',
                'email': 'james.martinez@clinic.com',
                'specialty': 'General Practice', 'city': 'New York',
                'exp': 15, 'fee': 80.00, 'rating': 4.6,
                'bio': 'Experienced GP providing comprehensive primary care for patients of all ages. Strong focus on preventive medicine and lifestyle coaching.',
                'license': 'LIC-004567',
            },
        ]

        doctors = []
        for d in doctor_data:
            # Create User
            user, created = User.objects.get_or_create(
                username=d['username'],
                defaults={
                    'first_name': d['first'], 'last_name': d['last'],
                    'email': d['email'],
                }
            )
            if created:
                user.set_password('pass1234')
                user.save()

            # UserProfile
            UserProfile.objects.get_or_create(user=user, defaults={'role': 'doctor', 'city': d['city']})

            # DoctorProfile
            spec = Specialty.objects.get(name=d['specialty'])
            profile, _ = DoctorProfile.objects.get_or_create(
                user=user,
                defaults={
                    'specialty':       spec,
                    'license_number':  d['license'],
                    'years_experience': d['exp'],
                    'consultation_fee': d['fee'],
                    'city':            d['city'],
                    'rating':          d['rating'],
                    'bio':             d['bio'],
                    'is_verified':     True,
                    'is_accepting_patients': True,
                }
            )
            doctors.append(profile)
            if created:
                self.stdout.write(f"  ➕ Doctor: Dr. {d['first']} {d['last']} ({d['specialty']})")

        return doctors

    # ─────────────────────────────────────────────────────────────────────────
    def _create_patients(self):
        patient_data = [
            {'username': 'patient1', 'first': 'Alice',  'last': 'Brown',  'email': 'alice@email.com',   'city': 'New York'},
            {'username': 'patient2', 'first': 'Bob',    'last': 'Taylor', 'email': 'bob@email.com',     'city': 'Los Angeles'},
            {'username': 'patient3', 'first': 'Carlos', 'last': 'Garcia', 'email': 'carlos@email.com',  'city': 'Chicago'},
        ]

        patients = []
        for p in patient_data:
            user, created = User.objects.get_or_create(
                username=p['username'],
                defaults={'first_name': p['first'], 'last_name': p['last'], 'email': p['email']}
            )
            if created:
                user.set_password('pass1234')
                user.save()

            UserProfile.objects.get_or_create(user=user, defaults={'role': 'patient', 'city': p['city']})
            patients.append(user)
            if created:
                self.stdout.write(f"  ➕ Patient: {p['first']} {p['last']}")

        return patients

    # ─────────────────────────────────────────────────────────────────────────
    def _create_slots(self, doctors):
        """Create weekly availability slots for each doctor."""
        # Each doctor gets Mon/Wed/Fri + Tue/Thu options
        schedules = [
            [(0, time(9,0), time(10,0)),  (0, time(11,0), time(12,0)),
             (2, time(9,0), time(10,0)),  (2, time(14,0), time(15,0)),
             (4, time(10,0), time(11,0))],  # Mon/Wed/Fri

            [(1, time(8,0),  time(9,0)),  (1, time(15,0), time(16,0)),
             (3, time(8,0),  time(9,0)),  (3, time(15,0), time(16,0)),
             (5, time(10,0), time(11,0))],  # Tue/Thu/Sat

            [(0, time(14,0), time(15,0)), (0, time(16,0), time(17,0)),
             (2, time(14,0), time(15,0)), (4, time(9,0),  time(10,0))],

            [(1, time(9,0),  time(10,0)), (1, time(11,0), time(12,0)),
             (3, time(9,0),  time(10,0)), (3, time(14,0), time(15,0)),
             (5, time(9,0),  time(10,0))],
        ]

        for doctor, schedule in zip(doctors, schedules):
            for day, start, end in schedule:
                slot, created = WeeklySlot.objects.get_or_create(
                    doctor=doctor, day_of_week=day, start_time=start,
                    defaults={'end_time': end, 'is_active': True}
                )
                if created:
                    self.stdout.write(f'  📅 Slot: {doctor.get_full_name()} – day {day} {start}')

    # ─────────────────────────────────────────────────────────────────────────
    def _create_appointments(self, doctors, patients):
        """Create sample appointments with various statuses."""
        today = date.today()

        appts_data = [
            # Upcoming confirmed
            {
                'doctor': doctors[0], 'patient': patients[0],
                'date': today + timedelta(days=3),
                'start': time(9, 0),  'end': time(10, 0),
                'status': 'confirmed', 'reason': 'Chest pain and shortness of breath',
                'fee': 150.00,
            },
            # Upcoming requested
            {
                'doctor': doctors[1], 'patient': patients[1],
                'date': today + timedelta(days=5),
                'start': time(8, 0),  'end': time(9, 0),
                'status': 'requested', 'reason': 'Annual child check-up',
                'fee': 100.00,
            },
            # Past completed with note
            {
                'doctor': doctors[2], 'patient': patients[0],
                'date': today - timedelta(days=10),
                'start': time(14, 0), 'end': time(15, 0),
                'status': 'completed', 'reason': 'Skin rash for 2 weeks',
                'fee': 120.00,
            },
            # Past cancelled
            {
                'doctor': doctors[3], 'patient': patients[2],
                'date': today - timedelta(days=7),
                'start': time(9, 0),  'end': time(10, 0),
                'status': 'cancelled', 'reason': 'General consultation',
                'fee': 80.00,
            },
            # Past completed
            {
                'doctor': doctors[0], 'patient': patients[2],
                'date': today - timedelta(days=20),
                'start': time(11, 0), 'end': time(12, 0),
                'status': 'completed', 'reason': 'Follow-up after ECG',
                'fee': 150.00,
            },
            # Future requested
            {
                'doctor': doctors[3], 'patient': patients[0],
                'date': today + timedelta(days=2),
                'start': time(9, 0),  'end': time(10, 0),
                'status': 'requested', 'reason': 'Routine blood pressure check',
                'fee': 80.00,
            },
        ]

        created_appts = []
        for a in appts_data:
            appt, created = Appointment.objects.get_or_create(
                doctor=a['doctor'],
                patient=a['patient'],
                appointment_date=a['date'],
                start_time=a['start'],
                defaults={
                    'end_time': a['end'],
                    'status':   a['status'],
                    'reason':   a['reason'],
                    'fee':      a['fee'],
                }
            )
            created_appts.append(appt)
            if created:
                self.stdout.write(f"  📋 Appointment: {appt.doctor.get_full_name()} ↔ {appt.patient.get_full_name()} [{a['status']}]")

        # Add medical notes to completed appointments
        completed = [a for a in created_appts if a.status == 'completed']
        notes_data = [
            {
                'diagnosis':    'Contact dermatitis – allergic reaction to nickel.',
                'prescription': 'Hydrocortisone cream 1% – apply twice daily for 7 days.\nCetirizine 10mg – once daily for 5 days.',
                'instructions': 'Avoid wearing nickel-containing jewellery. Keep skin moisturised.',
                'follow_up':    today + timedelta(days=14),
            },
            {
                'diagnosis':    'Hypertensive heart disease – Stage 1 hypertension confirmed by Holter monitor.',
                'prescription': 'Amlodipine 5mg – once daily.\nAspirin 81mg – once daily.',
                'instructions': 'Low-sodium diet. Daily 30-minute walks. Monitor BP at home.',
                'follow_up':    today + timedelta(days=30),
            },
        ]

        for appt, note_data in zip(completed, notes_data):
            if not appt.medical_notes.exists():
                MedicalNote.objects.create(
                    appointment=appt,
                    written_by=appt.doctor.user,
                    **note_data,
                )
                self.stdout.write(f'  📝 Medical note → Appt #{appt.pk}')
