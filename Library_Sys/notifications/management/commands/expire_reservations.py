from django.core.management.base import BaseCommand
from reservations.utils import expire_old_reservations

class Command(BaseCommand):
    help = "Expire old reservations"

    def handle(self,*args,**kwargs):
        count=expire_old_reservations()
        self.stdout.write(self.style.SUCCESS(f"{count} reservations expired"))

