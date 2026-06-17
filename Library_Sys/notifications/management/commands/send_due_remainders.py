from django.core.management.base import BaseCommand
from notifications.tasks import send_due_date_reminders

class Command(BaseCommand):
    help = "Send due date reminders"

    def handle(self,*args,**kwargs):
        send_due_date_reminders.delay()
        self.stdout.write(
            self.style.SUCCESS("Due date reminders sent")
        )