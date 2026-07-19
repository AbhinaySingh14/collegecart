from django.core.management.base import BaseCommand

from messaging.utils import delete_old_messages


class Command(BaseCommand):
    help = 'Delete messages older than 30 days.'

    def handle(self, *args, **options):
        deleted_count, _ = delete_old_messages()
        self.stdout.write(self.style.SUCCESS(f'Deleted {deleted_count} old message(s).'))
