# userauth/management/commands/setup_disaster_aid.py
from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
from django.db import transaction
from django.contrib.auth import get_user_model
import os

User = get_user_model()

class Command(BaseCommand):
    help = "Set up Disaster Aid groups, permissions, and optional users"

    def add_arguments(self, parser):
        parser.add_argument(
            "--create-superuser",
            action="store_true",
            help="Create default superuser from environment variables",
        )
        parser.add_argument(
            "--create-demo-data",
            action="store_true",
            help="Create demo users for testing",
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.NOTICE("Starting Disaster Aid setup..."))

        self.create_groups_and_permissions()
        self.stdout.write(self.style.SUCCESS("Groups and permissions configured."))

        if options["create_superuser"]:
            self.create_superuser_from_env()

        if options["create_demo_data"]:
            self.create_demo_users()

        self.stdout.write(self.style.SUCCESS("Disaster Aid setup complete."))

    def create_groups_and_permissions(self):
        groups_permissions = {
            "Emergency Responders": [
                "view_emergencyrequest", "change_emergencyrequest",
                "add_response", "change_response", "view_disaster"
            ],
            "Medical Personnel": [
                "view_emergencyrequest", "change_emergencyrequest",
                "add_response", "change_response", "view_disaster"
            ],
            "Volunteers": [
                "view_emergencyrequest", "add_response", "view_disaster"
            ],
            "Coordinators": [
                "view_user", "change_user", "view_emergencyrequest",
                "change_emergencyrequest", "add_disaster", "change_disaster"
            ],
            "Victims": [
                "add_emergencyrequest", "view_emergencyrequest"
            ],
            "Donors": [
                "add_donation", "view_donation"
            ],
            "Logistics Staff": [
                "view_resource", "add_resource", "change_resource", "delete_resource"
            ],
        }

        for grp_name, perm_codenames in groups_permissions.items():
            group, created = Group.objects.get_or_create(name=grp_name)
            if created:
                self.stdout.write(self.style.SUCCESS(f"Created group: {grp_name}"))

            for codename in perm_codenames:
                perms = Permission.objects.filter(codename=codename)
                if perms.exists():
                    group.permissions.add(*perms)
                else:
                    self.stdout.write(self.style.WARNING(f"Permission not found: {codename}"))

    def create_superuser_from_env(self):
        email = os.getenv("SUPERUSER_EMAIL", "admin@disasteraid.com")
        phone = os.getenv("SUPERUSER_PHONE", "+1234567890")
        password = os.getenv("SUPERUSER_PASSWORD", "admin123")
        username = os.getenv("SUPERUSER_USERNAME", "admin")

        if User.objects.filter(email=email).exists():
            self.stdout.write(self.style.WARNING("Superuser already exists."))
            return

        with transaction.atomic():
            User.objects.create_superuser(
                email=email,
                username=username,
                phone=phone,
                password=password
            )
            self.stdout.write(self.style.SUCCESS(f"Created superuser: {email}"))

    def create_demo_users(self):
        demo_users = [
            {"email": "responder@demo.com", "username": "fire_chief", "first_name": "John", "last_name": "Smith", "user_type": "responder", "phone": "+1234567801", "group": "Emergency Responders"},
            {"email": "doctor@demo.com", "username": "dr_jones", "first_name": "Sarah", "last_name": "Jones", "user_type": "medical", "phone": "+1234567802", "group": "Medical Personnel"},
            {"email": "volunteer@demo.com", "username": "volunteer1", "first_name": "Mike", "last_name": "Wilson", "user_type": "volunteer", "phone": "+1234567803", "group": "Volunteers"},
            {"email": "victim@demo.com", "username": "victim1", "first_name": "Emma", "last_name": "Davis", "user_type": "victim", "phone": "+1234567804", "group": "Victims"},
            {"email": "coordinator@demo.com", "username": "coordinator1", "first_name": "Robert", "last_name": "Brown", "user_type": "coordinator", "phone": "+1234567805", "group": "Coordinators"},
            {"email": "donor@demo.com", "username": "donor1", "first_name": "Lisa", "last_name": "Taylor", "user_type": "donor", "phone": "+1234567806", "group": "Donors"},
            {"email": "logistics@demo.com", "username": "logistics1", "first_name": "David", "last_name": "Anderson", "user_type": "logistics", "phone": "+1234567807", "group": "Logistics Staff"},
        ]

        with transaction.atomic():
            for u in demo_users:
                if User.objects.filter(email=u["email"]).exists():
                    self.stdout.write(f"Demo user already exists: {u['email']}")
                    continue
                user = User.objects.create_user(
                    email=u["email"], username=u["username"], phone=u["phone"],
                    first_name=u["first_name"], last_name=u["last_name"],
                    user_type=u["user_type"], password="demo123"
                )
                group_name = u.get("group")
                if group_name:
                    group = Group.objects.filter(name=group_name).first()
                    if group:
                        user.groups.add(group)
                    else:
                        self.stdout.write(self.style.WARNING(f"Group not found: {group_name}"))
                self.stdout.write(self.style.SUCCESS(f"Created demo user: {u['email']} (password=demo123)")))
