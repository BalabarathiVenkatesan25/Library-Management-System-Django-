from django.core.management.base import BaseCommand
from borrowings.utils import mark_overdue_borrowings

class Command(BaseCommand):
    help = "Mark overdue borrowings"

    def handle(self,*args,**kwargs):
        count=mark_overdue_borrowings()
        self.stdout.write(self.style.SUCCESS(f"{count} borrowings marked as overdue."))