import os

from django.core.management.base import BaseCommand
from django.core.management import call_command
from api.models import User

class Command(BaseCommand):
    help = 'Seeds the database with initial data (Users, Articles, Exercises, Recipes)'

    def handle(self, *args, **kwargs):
        self.stdout.write('Seeding data...')

        # 1. Superuser, only when ADMIN_PASSWORD is provided. There is no default
        #    password: a known one would be a public administrator account.
        admin_password = os.environ.get('ADMIN_PASSWORD', '')
        if admin_password and not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@fitwell.local', admin_password)
            self.stdout.write(self.style.SUCCESS('Created superuser "admin" (password from ADMIN_PASSWORD)'))
        elif not admin_password:
            self.stdout.write('ADMIN_PASSWORD is not set: no superuser created')

        # 2. Call specialized seed commands
        self.stdout.write('Calling seed_blog...')
        call_command('seed_blog')

        self.stdout.write('Calling seed_exercises...')
        call_command('seed_exercises')
        
        self.stdout.write('Calling seed_recipes...')
        call_command('seed_recipes')

        self.stdout.write(self.style.SUCCESS('Database seeded successfully!'))
