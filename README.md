<div align="center">

# 🏥 YourDoctorHere

### Telemedicine Appointment Scheduling Platform

*A full-stack Django web application connecting patients with doctors*

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.2-092E20?style=for-the-badge&logo=django&logoColor=white)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-7952B3?style=for-the-badge&logo=bootstrap&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)

</div>

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [Getting Started](#-getting-started)
- [Demo Credentials](#-demo-credentials)
- [URL Reference](#-url-reference)
- [Team](#-team)

---

## 🌐 Overview

**YourDoctorHere** is a university-level telemedicine platform built with Django following the strict **MVT (Model-View-Template)** architecture.

The platform connects **patients** with **doctors**, allowing:
- Patients to **search, filter, and book** appointments with verified specialists
- Doctors to **manage availability**, confirm appointments, and issue **medical notes**
- A full **appointment lifecycle**: `Requested → Confirmed → Completed / Cancelled`

> 📚 Built as an academic project for the **Digital Culture / Partie 1** course at **UM6P College of Computing** — 2025/2026.

---

## ✨ Features

### 👤 Patient
| Feature | Description |
|---------|-------------|
| 🔍 Doctor Search | Filter by specialty, city, or name using ORM `Q` objects |
| 📋 Doctor Profiles | View ratings, fees, experience, bio, and weekly availability |
| 📅 Appointment Booking | Book with automatic **double-booking prevention** |
| 📜 Appointment History | Track all bookings with status filter tabs |
| 🗒️ Medical Notes | View diagnosis, prescriptions, and follow-up dates |
| ❌ Cancellation | Cancel upcoming appointments in one click |

### 🩺 Doctor
| Feature | Description |
|---------|-------------|
| 🗓️ Weekly Slots | Define recurring availability (day + time range) |
| 📊 Dashboard | Today's schedule + pending requests at a glance |
| ✅ Appointment Management | Confirm, cancel, and mark appointments as completed |
| 📝 Medical Notes | Issue structured diagnoses, prescriptions, and instructions |
| ✏️ Profile Setup | Full professional profile with specialty and consultation fee |

### 🔐 General
- Session-based authentication (register / login / logout)
- Role-based access control (Patient vs Doctor)
- CSRF protection on all forms
- Flash messages on every action
- Django Admin panel fully configured

---

## 🛠 Tech Stack

| Layer | Technology |
|-------|-----------|
| **Backend** | Django 5.2 (MVT, FBVs, ORM) |
| **Database** | SQLite (dev) |
| **Frontend** | Bootstrap 5.3 + Custom CSS |
| **Icons** | Bootstrap Icons 1.11 |
| **Fonts** | Google Fonts — Inter + Outfit |
| **Auth** | Django `contrib.auth` (session-based) |
| **Forms** | Django `ModelForm` + `forms.Form` |
| **Templating** | Django Template Language (DTL) |

---

## 🗂 Project Structure

```
YourDoctorHere/
│
├── core/                        # Django project config
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── accounts/                    # Authentication & profiles
│   ├── models.py                # UserProfile (OneToOne → User)
│   ├── views.py                 # register, login, logout, dashboard
│   ├── forms.py                 # RegisterForm, LoginForm, ProfileForm
│   └── urls.py
│
├── doctors/                     # Doctor management
│   ├── models.py                # Specialty, DoctorProfile, WeeklySlot
│   ├── views.py                 # doctor_list, doctor_detail, slots, dashboard
│   ├── forms.py                 # DoctorProfileForm, WeeklySlotForm
│   ├── urls.py
│   └── management/commands/
│       └── seed_data.py         # Demo data seeder
│
├── appointments/                # Booking & lifecycle
│   ├── models.py                # Appointment (status machine), MedicalNote
│   ├── views.py                 # book, history, detail, cancel
│   ├── forms.py                 # AppointmentForm, MedicalNoteForm
│   └── urls.py
│
├── templates/                   # All DTL templates
│   ├── base.html
│   ├── accounts/
│   ├── doctors/
│   └── appointments/
│
├── static/
│   └── css/style.css            # Custom design system
│
├── report.tex                   # Academic report (LaTeX)
├── manage.py
└── db.sqlite3
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.11+
- pip

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/souhaibaks/YourDoctorHere.git
cd YourDoctorHere

# 2. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install django pillow

# 4. Apply database migrations
python manage.py makemigrations
python manage.py migrate

# 5. Seed demo data (doctors, patients, appointments)
python manage.py seed_data

# 6. Start the development server
python manage.py runserver
```

Open your browser at **http://127.0.0.1:8000** 🎉

---

## 🔑 Demo Credentials

| Role | Username | Password | Profile |
|------|----------|----------|---------|
| **Admin** | `admin` | `admin1234` | Django admin panel |
| **Doctor** | `doctor1` | `pass1234` | Dr. Sarah Johnson — Cardiology |
| **Doctor** | `doctor2` | `pass1234` | Dr. Michael Chen — Pediatrics |
| **Doctor** | `doctor3` | `pass1234` | Dr. Emma Williams — Dermatology |
| **Doctor** | `doctor4` | `pass1234` | Dr. James Martinez — General Practice |
| **Patient** | `patient1` | `pass1234` | Alice Brown |
| **Patient** | `patient2` | `pass1234` | Bob Taylor |
| **Patient** | `patient3` | `pass1234` | Carlos Garcia |

> Admin panel: **http://127.0.0.1:8000/admin/**

---

## 🗺 URL Reference

| URL | Description | Access |
|-----|-------------|--------|
| `/` | Homepage — doctor search | Public |
| `/doctors/<pk>/` | Doctor profile | Public |
| `/accounts/register/` | Register account | Public |
| `/accounts/login/` | Login | Public |
| `/appointments/book/<pk>/` | Book appointment | Patient |
| `/appointments/history/` | Appointment history | Patient |
| `/appointments/<pk>/view/` | Appointment detail + notes | Patient |
| `/doctor/dashboard/` | Doctor dashboard | Doctor |
| `/doctor/slots/` | Manage weekly slots | Doctor |
| `/doctor/appointments/` | All appointments | Doctor |
| `/appointments/manage/<pk>/` | Manage appointment | Doctor |
| `/admin/` | Django Admin | Superuser |

---

## 🗃️ Data Model Summary

```
User (Django built-in)
 ├── UserProfile      (OneToOne) — role: patient | doctor
 └── DoctorProfile    (OneToOne)
       ├── Specialty  (ForeignKey)
       └── WeeklySlot (ForeignKey, many)

Appointment  ── doctor  → DoctorProfile
             ── patient → User
             └── MedicalNote (many)
```

**Appointment status lifecycle:**
```
REQUESTED ──(confirm)──► CONFIRMED ──(add note)──► COMPLETED
          ↘                        ↗
           ──────(cancel)──────► CANCELLED
```

---

## 👥 Team

| Name | GitHub |
|------|--------|
| **Aksikas Mohamed Souhaib** | [@souhaibaks](https://github.com/souhaibaks) |
| **Benali Amine** | [@AmineBenali1](https://github.com/AmineBenali1) |
| **Baouzil Yasser** | [@xxxxxxxx15339](https://github.com/xxxxxxxx15339) |

> 🎓 **UM6P College of Computing** — Digital Culture / Partie 1 — 2025/2026

---

<div align="center">

Made with ❤️ using Django

</div>
