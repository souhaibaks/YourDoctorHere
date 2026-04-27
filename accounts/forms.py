"""
accounts/forms.py
=================
Registration + Profile forms using ModelForm and Form.
Demonstrates: forms.Form, forms.ModelForm, clean() validation, widgets.
"""

from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import AuthenticationForm
from .models import UserProfile


# ─── Bootstrap mixin ───────────────────────────────────────────────────────────
class BootstrapMixin:
    """Add Bootstrap classes to all form fields automatically."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            css = widget.attrs.get('class', '')
            if isinstance(widget, forms.CheckboxInput):
                widget.attrs['class'] = f'{css} form-check-input'.strip()
            elif isinstance(widget, forms.Select):
                widget.attrs['class'] = f'{css} form-select'.strip()
            elif isinstance(widget, (forms.Textarea,)):
                widget.attrs['class'] = f'{css} form-control'.strip()
            else:
                widget.attrs['class'] = f'{css} form-control'.strip()


# ─── Registration Form (forms.Form) ───────────────────────────────────────────
class RegisterForm(BootstrapMixin, forms.Form):
    """
    Custom registration form (not ModelForm) to demonstrate forms.Form usage.
    Includes cross-field validation via clean().
    """
    first_name = forms.CharField(max_length=50, label="First Name")
    last_name  = forms.CharField(max_length=50, label="Last Name")
    email      = forms.EmailField(label="Email Address")
    username   = forms.CharField(max_length=150, label="Username")
    role       = forms.ChoiceField(
        choices=UserProfile.ROLE_CHOICES,
        label="I am a",
    )
    password1  = forms.CharField(
        widget=forms.PasswordInput,
        label="Password",
        min_length=8,
    )
    password2  = forms.CharField(
        widget=forms.PasswordInput,
        label="Confirm Password",
    )

    def clean_username(self):
        """Validate username uniqueness."""
        username = self.cleaned_data.get('username')
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("This username is already taken.")
        return username

    def clean_email(self):
        """Validate email uniqueness."""
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def clean(self):
        """Cross-field validation: password match."""
        cleaned = super().clean()
        p1 = cleaned.get('password1')
        p2 = cleaned.get('password2')
        if p1 and p2 and p1 != p2:
            raise forms.ValidationError("Passwords do not match.")
        return cleaned


# ─── Login Form ────────────────────────────────────────────────────────────────
class LoginForm(BootstrapMixin, AuthenticationForm):
    """Styled login form extending Django's built-in AuthenticationForm."""
    pass


# ─── UserProfile ModelForm ─────────────────────────────────────────────────────
class UserProfileForm(BootstrapMixin, forms.ModelForm):
    """
    ModelForm for UserProfile.
    Demonstrates: ModelForm, Meta inner class, exclude, widgets.
    """
    # Additional User fields surfaced in the form
    first_name = forms.CharField(max_length=50, required=False)
    last_name  = forms.CharField(max_length=50, required=False)
    email      = forms.EmailField(required=False)

    class Meta:
        model   = UserProfile
        exclude = ['user', 'role', 'created_at', 'updated_at']
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
            'bio':           forms.Textarea(attrs={'rows': 4}),
            'address':       forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Pre-populate User fields from instance
        if self.instance and self.instance.pk:
            self.fields['first_name'].initial = self.instance.user.first_name
            self.fields['last_name'].initial  = self.instance.user.last_name
            self.fields['email'].initial      = self.instance.user.email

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
