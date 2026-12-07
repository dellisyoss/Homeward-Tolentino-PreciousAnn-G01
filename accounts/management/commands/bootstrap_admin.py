import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from homeward.settings import is_placeholder


class Command(BaseCommand):
    help = "Create an initial administrator account from BOOTSTRAP_ADMIN_* environment variables if unset."

    def handle(self, *args, **options):
        email = os.environ.get("BOOTSTRAP_ADMIN_EMAIL", "").strip()
        password = os.environ.get("BOOTSTRAP_ADMIN_PASSWORD", "").strip()
        full_name = os.environ.get("BOOTSTRAP_ADMIN_NAME", "").strip() or "Administrator"

        if is_placeholder(email) or is_placeholder(password):
            self.stdout.write("Bootstrap admin skipped (BOOTSTRAP_ADMIN_EMAIL / BOOTSTRAP_ADMIN_PASSWORD not set).")
            return

        User = get_user_model()
        normalized_email = User.objects.normalize_email(email)
        if User.objects.filter(email=normalized_email).exists():
            self.stdout.write("Bootstrap admin already exists; skipping.")
            return

        User.objects.create_superuser(
            email=normalized_email,
            full_name=full_name,
            password=password,
        )
        self.stdout.write(self.style.SUCCESS("Bootstrap admin account created."))
