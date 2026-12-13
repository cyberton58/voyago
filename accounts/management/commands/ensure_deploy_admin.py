import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Create or promote the configured deployment administrator."

    def handle(self, *args, **options):
        username = os.environ.get("INITIAL_ADMIN_USERNAME", "").strip()
        password = os.environ.get("INITIAL_ADMIN_PASSWORD", "")
        if not username or not password:
            self.stdout.write("No initial admin credentials configured; skipping.")
            return

        user_model = get_user_model()
        user, created = user_model.objects.get_or_create(username=username)
        needs_save = False
        if created or not user.is_staff or not user.is_superuser:
            user.is_staff = True
            user.is_superuser = True
            user.set_password(password)
            needs_save = True
        if needs_save:
            user.save()
        self.stdout.write(self.style.SUCCESS(f"Deployment admin {username!r} is ready."))
