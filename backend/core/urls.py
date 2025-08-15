from django.contrib import admin   # <-- Add this line
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/userauth/', include('userauth.urls')),
    path('api/resources/', include('resources.urls')),
]
