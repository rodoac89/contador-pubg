"""Rutas del proyecto. La API vive bajo ``/api/`` y el admin de Django bajo ``/admin/``."""

from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('api.urls')),
    
]
