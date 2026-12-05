from django.core.management.base import BaseCommand

from api.services.demo import purge_expired_demo_users


class Command(BaseCommand):
    help = 'Deletes demo accounts older than 24 hours'

    def handle(self, *args, **options):
        self.stdout.write(f'purge_demo_users: {purge_expired_demo_users()} rows deleted')
