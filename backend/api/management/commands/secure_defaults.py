import os

from django.core.management.base import BaseCommand

from api.models import User

# Passwords that earlier versions of the seed scripts gave to shared accounts.
# They are in the public repository, so an account still using one is open to anyone.
KNOWN_DEFAULTS = {
    'admin': 'adminpassword',
    'demo@fitwell.com': 'demo123',
}


class Command(BaseCommand):
    help = 'Locks accounts that still use a password published in the repository'

    def handle(self, *args, **options):
        admin_password = os.environ.get('ADMIN_PASSWORD', '')
        for identifier, password in KNOWN_DEFAULTS.items():
            field = 'email' if '@' in identifier else 'username'
            user = User.objects.filter(**{field: identifier}).first()
            if not user or not user.check_password(password):
                continue
            if user.is_superuser and admin_password:
                user.set_password(admin_password)
                note = 'password replaced by ADMIN_PASSWORD'
            else:
                user.set_unusable_password()
                note = 'password disabled'
            user.save(update_fields=['password'])
            self.stdout.write(self.style.WARNING(f'{identifier}: default password found, {note}'))
        self.stdout.write('secure_defaults: done')
