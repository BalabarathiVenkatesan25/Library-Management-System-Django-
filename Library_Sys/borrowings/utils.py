from django.utils import timezone
from .models import Borrowing

def mark_overdue_borrowings():
    overdue_borrowings=Borrowing.objects.filter(
        status="borrowed",
        due_date__lt=timezone.now()
    )
    count=overdue_borrowings.update(status="overdue")
    return count