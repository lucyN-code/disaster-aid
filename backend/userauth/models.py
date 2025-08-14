# userauth/models.py
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import RegexValidator
from django.utils import timezone

phone_regex = RegexValidator(
    regex=r'^\+?1?\d{9,15}$',
    message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed."
)


class CustomUser(AbstractUser):
    """
    Custom user for Disaster Aid project.
    Uses email as USERNAME_FIELD; phone is stored and (optionally) unique.
    Keep this model stable — changing AUTH_USER_MODEL later is painful.
    """

    USER_TYPES = [
        ('responder', 'Emergency Responder'),
        ('victim', 'Victim/Requester'),
        ('volunteer', 'Volunteer'),
        ('donor', 'Donor/Sponsor'),
        ('coordinator', 'Coordinator/Admin'),
        ('medical', 'Medical Personnel'),
        ('logistics', 'Logistics/Support Staff'),
    ]

    VERIFICATION_STATUS = [
        ('unverified', 'Unverified'),
        ('pending', 'Pending Verification'),
        ('verified', 'Verified'),
        ('rejected', 'Rejected'),
        ('suspended', 'Suspended'),
    ]

    # Core fields
    email = models.EmailField(unique=True, db_index=True)
    user_type = models.CharField(max_length=20, choices=USER_TYPES, db_index=True)

    # Phone fields — allow null so multiple NULLs do not violate uniqueness in Postgres
    phone = models.CharField(validators=[phone_regex], max_length=17, blank=True, null=True, unique=True)
    alternate_phone = models.CharField(validators=[phone_regex], max_length=17, blank=True, null=True)

    # Address fields
    address_line1 = models.CharField(max_length=255, blank=True, null=True)
    address_line2 = models.CharField(max_length=255, blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)
    state_province = models.CharField(max_length=100, blank=True, null=True)
    postal_code = models.CharField(max_length=20, blank=True, null=True)
    country = models.CharField(max_length=100, default='India')

    # Geo location — using DecimalFields is OK; consider switching to PointField if you use PostGIS spatial queries
    current_latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    current_longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    location_last_updated = models.DateTimeField(null=True, blank=True)

    # Profile
    profile_image = models.ImageField(upload_to='profiles/%Y/%m/', blank=True, null=True)
    date_of_birth = models.DateField(blank=True, null=True)
    gender = models.CharField(
        max_length=20,
        choices=[
            ('male', 'Male'),
            ('female', 'Female'),
            ('non_binary', 'Non-binary'),
            ('other', 'Other'),
            ('prefer_not_to_say', 'Prefer not to say'),
        ],
        blank=True,
        null=True
    )

    primary_language = models.CharField(max_length=50, default='English')
    languages_spoken = models.CharField(max_length=200, blank=True, null=True)
    communication_preferences = models.JSONField(default=dict, blank=True)

    # Verification & status
    verification_status = models.CharField(max_length=15, choices=VERIFICATION_STATUS, default='unverified')
    verification_documents = models.FileField(upload_to='verification/%Y/%m/', blank=True, null=True)
    verification_notes = models.TextField(blank=True, null=True)
    verified_by = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        limit_choices_to={'user_type': 'coordinator'},
        related_name='verified_users'
    )
    verified_at = models.DateTimeField(null=True, blank=True)

    is_active_in_system = models.BooleanField(default=True)
    is_available = models.BooleanField(default=True)
    status_message = models.CharField(max_length=200, blank=True, null=True)

    # Emergency contact
    emergency_contact_name = models.CharField(max_length=100, blank=True, null=True)
    emergency_contact_phone = models.CharField(validators=[phone_regex], max_length=17, blank=True, null=True)
    emergency_contact_relationship = models.CharField(max_length=50, blank=True, null=True)
    emergency_contact_email = models.EmailField(blank=True, null=True)

    # Medical info
    blood_type = models.CharField(max_length=5, blank=True, null=True)
    medical_conditions = models.TextField(blank=True, null=True)
    allergies = models.TextField(blank=True, null=True)
    medications = models.TextField(blank=True, null=True)

    # System timestamps & tracking
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_login_ip = models.GenericIPAddressField(null=True, blank=True)
    last_activity = models.DateTimeField(default=timezone.now)

    # Notifications flags
    email_notifications = models.BooleanField(default=True)
    sms_notifications = models.BooleanField(default=False)
    push_notifications = models.BooleanField(default=True)
    emergency_notifications = models.BooleanField(default=True)

    # Use email as primary identifier
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'user_type', 'first_name', 'last_name']

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        indexes = [
            models.Index(fields=['user_type']),
            models.Index(fields=['verification_status']),
            models.Index(fields=['is_active', 'is_active_in_system']),
            models.Index(fields=['created_at']),
            models.Index(fields=['city', 'state_province']),
        ]

    def __str__(self):
        # get_full_name uses first_name/last_name from AbstractUser
        return f"{self.get_full_name() or self.username} ({self.get_user_type_display()})"

    def touch_last_activity(self):
        self.last_activity = timezone.now()
        self.save(update_fields=['last_activity'])

    def get_full_address(self):
        parts = [self.address_line1, self.address_line2, self.city, self.state_province, self.postal_code, self.country]
        return ', '.join([p for p in parts if p])

    def can_respond_to_emergencies(self):
        return (
            self.is_active and
            self.is_active_in_system and
            self.verification_status == 'verified' and
            self.user_type in ['responder', 'medical', 'volunteer', 'coordinator'] and
            self.is_available
        )

    # quick properties
    @property
    def is_responder(self):
        return self.user_type == 'responder'

    @property
    def is_victim(self):
        return self.user_type == 'victim'

    @property
    def is_volunteer(self):
        return self.user_type == 'volunteer'

    @property
    def is_donor(self):
        return self.user_type == 'donor'

    @property
    def is_coordinator(self):
        return self.user_type == 'coordinator'

    @property
    def is_medical_personnel(self):
        return self.user_type == 'medical'

    @property
    def is_logistics_staff(self):
        return self.user_type == 'logistics'


class UserSession(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='sessions')
    session_key = models.CharField(max_length=40, unique=True)
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField(blank=True, null=True)
    device_info = models.JSONField(default=dict, blank=True)
    location_info = models.JSONField(default=dict, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    last_activity = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-last_activity']

    def __str__(self):
        return f"{self.user.email} - {self.ip_address}"


class UserNotificationPreference(models.Model):
    NOTIFICATION_TYPES = [
        ('emergency_alert', 'Emergency Alert'),
        ('request_assigned', 'Request Assigned'),
        ('request_update', 'Request Update'),
        ('resource_available', 'Resource Available'),
        ('disaster_declared', 'Disaster Declared'),
        ('training_reminder', 'Training Reminder'),
        ('system_maintenance', 'System Maintenance'),
        ('volunteer_opportunity', 'Volunteer Opportunity'),
    ]

    DELIVERY_METHODS = [
        ('email', 'Email'),
        ('sms', 'SMS'),
        ('push', 'Push Notification'),
        ('in_app', 'In-App Notification'),
    ]

    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='notification_preferences')
    notification_type = models.CharField(max_length=30, choices=NOTIFICATION_TYPES)
    delivery_method = models.CharField(max_length=10, choices=DELIVERY_METHODS)
    is_enabled = models.BooleanField(default=True)
    quiet_hours_start = models.TimeField(null=True, blank=True)
    quiet_hours_end = models.TimeField(null=True, blank=True)

    class Meta:
        unique_together = ['user', 'notification_type', 'delivery_method']

    def __str__(self):
        return f"{self.user.email} - {self.notification_type} via {self.delivery_method}"


        from django.db import models
from django.contrib.auth.models import User

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(blank=True, null=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.username

