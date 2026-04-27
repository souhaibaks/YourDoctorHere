"""
doctors/forms.py
================
DoctorProfileForm, WeeklySlotForm
Demonstrates: ModelForm, ForeignKey widget overrides, field validation.
"""

from django import forms
from .models import DoctorProfile, WeeklySlot, Specialty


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


class DoctorProfileForm(BootstrapMixin, forms.ModelForm):
    """
    ModelForm for DoctorProfile.
    Doctors fill this out to set up / update their professional profile.
    """

    # Surface User fields
    first_name = forms.CharField(max_length=50)
    last_name  = forms.CharField(max_length=50)
    email      = forms.EmailField()

    class Meta:
        model   = DoctorProfile
        exclude = ['user', 'is_verified', 'rating', 'created_at', 'updated_at']
        widgets = {
            'bio':     forms.Textarea(attrs={'rows': 5}),
            'address': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields['first_name'].initial = self.instance.user.first_name
            self.fields['last_name'].initial  = self.instance.user.last_name
            self.fields['email'].initial      = self.instance.user.email

    def clean_consultation_fee(self):
        """Validate fee is positive."""
        fee = self.cleaned_data.get('consultation_fee')
        if fee is not None and fee < 0:
            raise forms.ValidationError("Consultation fee cannot be negative.")
        return fee

    def save(self, commit=True):
        profile = super().save(commit=False)
        if commit:
            profile.save()
            user = profile.user
            user.first_name = self.cleaned_data.get('first_name', '')
            user.last_name  = self.cleaned_data.get('last_name', '')
            user.email      = self.cleaned_data.get('email', '')
            user.save()
        return profile


class WeeklySlotForm(BootstrapMixin, forms.ModelForm):
    """
    ModelForm for WeeklySlot.
    Doctors define their recurring weekly availability.
    """

    class Meta:
        model   = WeeklySlot
        exclude = ['doctor']
        widgets = {
            'start_time': forms.TimeInput(attrs={'type': 'time'}),
            'end_time':   forms.TimeInput(attrs={'type': 'time'}),
        }

    def clean(self):
        """Validate start_time < end_time."""
        cleaned    = super().clean()
        start_time = cleaned.get('start_time')
        end_time   = cleaned.get('end_time')
        if start_time and end_time and start_time >= end_time:
            raise forms.ValidationError("Start time must be before end time.")
        return cleaned


class DoctorSearchForm(forms.Form):
    """
    Simple search form for patients to filter doctors.
    Demonstrates: forms.Form with ChoiceField and CharField.
    """
    specialty = forms.ModelChoiceField(
        queryset=Specialty.objects.all(),
        required=False,
        empty_label="All Specialties",
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    city = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class':       'form-control',
            'placeholder': 'City...',
        }),
    )
    name = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class':       'form-control',
            'placeholder': 'Doctor name...',
        }),
    )
