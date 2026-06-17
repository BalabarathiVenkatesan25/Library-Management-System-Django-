from django.core.management.base import BaseCommand
from notifications.tasks import send_overdue_notifications

class Command(BaseCommand):
    help = "Send overdue notifications"

    def handle(self,*args,**kwargs):
        send_overdue_notifications.delay()
        self.stdout.write(self.style.SUCCESS("Overdue notifications sent"))