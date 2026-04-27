"""
core/urls.py – Root URL Configuration
Delegates to each app's urls.py using include().
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView

urlpatterns = [
    # Django admin
    path('admin/', admin.site.urls),

    # Home redirect → doctor list
    path('', include('doctors.urls')),

    # Authentication (login/logout/register)
    path('accounts/', include('accounts.urls')),

    # Appointments
    path('appointments/', include('appointments.urls')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
