# userauth/admin.py
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django.utils import timezone
from .models import CustomUser, UserSession, UserNotificationPreference


class CustomUserCreationForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = ('email', 'username', 'user_type', 'first_name', 'last_name', 'phone')


class CustomUserChangeForm(UserChangeForm):
    class Meta:
        model = CustomUser
        fields = '__all__'


class UserNotificationPreferenceInline(admin.TabularInline):
    model = UserNotificationPreference
    extra = 0
    fields = ('notification_type', 'delivery_method', 'is_enabled')


class UserSessionInline(admin.TabularInline):
    model = UserSession
    extra = 0
    readonly_fields = ('session_key', 'ip_address', 'user_agent', 'created_at', 'last_activity')
    fields = ('session_key', 'ip_address', 'is_active', 'created_at', 'last_activity')

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    add_form = CustomUserCreationForm
    form = CustomUserChangeForm
    model = CustomUser

    list_display = (
        'email', 'username', 'get_full_name', 'user_type',
        'verification_status', 'is_active', 'is_available',
        'created_at', 'last_activity'
    )

    list_filter = (
        'user_type', 'verification_status', 'is_active',
        'is_available', 'created_at', 'country', 'gender'
    )

    search_fields = ('email', 'username', 'first_name', 'last_name', 'phone')
    ordering = ('-created_at',)
    readonly_fields = ('created_at', 'updated_at', 'last_login', 'last_activity', 'location_last_updated', 'verified_at')

    fieldsets = (
        ('Authentication', {'fields': ('email', 'username', 'password', 'user_type')}),
        ('Personal Information', {'fields': (('first_name', 'last_name'), ('date_of_birth', 'gender'), 'profile_image', ('primary_language', 'languages_spoken'))}),
        ('Contact Information', {'fields': (('phone', 'alternate_phone'), ('address_line1', 'address_line2'), ('city', 'state_province'), ('postal_code', 'country'))}),
        ('Location', {'fields': (('current_latitude', 'current_longitude'), 'location_last_updated'), 'classes': ('collapse',)}),
        ('Emergency Contact', {'fields': ('emergency_contact_name', ('emergency_contact_phone', 'emergency_contact_email'), 'emergency_contact_relationship'), 'classes': ('collapse',)}),
        ('Medical Information', {'fields': ('blood_type', 'medical_conditions', ('allergies', 'medications')), 'classes': ('collapse',)}),
        ('Verification', {'fields': ('verification_status', 'verification_documents', 'verification_notes', ('verified_by', 'verified_at'))}),
        ('System Status', {'fields': (('is_active', 'is_active_in_system', 'is_available'), 'status_message')}),
        ('Notifications', {'fields': (('email_notifications', 'sms_notifications'), ('push_notifications', 'emergency_notifications')), 'classes': ('collapse',)}),
        ('System Information', {'fields': (('created_at', 'updated_at'), ('last_login', 'last_activity'), 'last_login_ip'), 'classes': ('collapse',)}),
        ('Permissions', {'fields': ('is_staff', 'is_superuser', 'groups', 'user_permissions')}),
    )

    add_fieldsets = (
        ('Required Information', {'classes': ('wide',), 'fields': ('email', 'username', 'user_type', 'first_name', 'last_name', 'password1', 'password2')}),
        ('Contact Information', {'classes': ('wide',), 'fields': ('phone', 'country')}),
    )

    inlines = [UserNotificationPreferenceInline, UserSessionInline]
    actions = ['verify_users', 'reject_verification', 'activate_users', 'deactivate_users']

    def get_full_name(self, obj):
        return obj.get_full_name() or obj.username
    get_full_name.short_description = 'Full Name'

    def verify_users(self, request, queryset):
        updated = queryset.update(verification_status='verified', verified_by=request.user, verified_at=timezone.now())
        self.message_user(request, f'{updated} users were successfully verified.')
    verify_users.short_description = 'Verify selected users'

    def reject_verification(self, request, queryset):
        updated = queryset.update(verification_status='rejected')
        self.message_user(request, f'{updated} users had their verification rejected.')
    reject_verification.short_description = 'Reject verification for selected users'

    def activate_users(self, request, queryset):
        updated = queryset.update(is_active=True, is_active_in_system=True)
        self.message_user(request, f'{updated} users were successfully activated.')
    activate_users.short_description = 'Activate selected users'

    def deactivate_users(self, request, queryset):
        updated = queryset.update(is_active=False, is_active_in_system=False)
        self.message_user(request, f'{updated} users were successfully deactivated.')
    deactivate_users.short_description = 'Deactivate selected users'


@admin.register(UserSession)
class UserSessionAdmin(admin.ModelAdmin):
    list_display = ('user', 'ip_address', 'get_device_info', 'is_active', 'created_at', 'last_activity')
    list_filter = ('is_active', 'created_at', 'last_activity')
    search_fields = ('user__email', 'user__username', 'ip_address')
    readonly_fields = ('session_key', 'ip_address', 'user_agent', 'device_info', 'location_info', 'created_at', 'last_activity')
    ordering = ('-last_activity',)

    def get_device_info(self, obj):
        if obj.device_info:
            return f"{obj.device_info.get('browser', 'Unknown')} on {obj.device_info.get('os', 'Unknown')}"
        return 'Unknown Device'
    get_device_info.short_description = 'Device'

    def has_add_permission(self, request):
        return False


@admin.register(UserNotificationPreference)
class UserNotificationPreferenceAdmin(admin.ModelAdmin):
    list_display = ('user', 'notification_type', 'delivery_method', 'is_enabled', 'quiet_hours_start', 'quiet_hours_end')
    list_filter = ('notification_type', 'delivery_method', 'is_enabled')
    search_fields = ('user__email', 'user__username')

# Customize admin site text
admin.site.site_header = 'Disaster Aid Management System'
admin.site.site_title = 'Disaster Aid Admin'
admin.site.index_title = 'Welcome to Disaster Aid Administration'
