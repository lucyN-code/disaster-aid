# backend/userauth/models.py

from django.contrib.auth.models import AbstractUser
from django.db import models

class CustomUser(AbstractUser):
    USER_TYPES = [
        ('responder', 'Emergency Responder'),
        ('victim', 'Victim/Requester'),
        ('volunteer', 'Volunteer'),
        ('donor', 'Donor/Sponsor'),
        ('coordinator', 'Coordinator/Admin'),
        ('medical', 'Medical Personnel'),
        ('logistics', 'Logistics/Support Staff'),
    ]

    email = models.EmailField(unique=True)
    user_type = models.CharField(max_length=20, choices=USER_TYPES, default='victim')
    is_verified = models.BooleanField(default=False)  # Optional: track verified users

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'user_type', 'first_name', 'last_name']

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.user_type})"
