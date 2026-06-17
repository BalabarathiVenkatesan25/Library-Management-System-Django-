from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from datetime import timedelta
from borrowings.models import Borrowing

@shared_task
def send_reservation_confirmation_email(email,book_title):
    subject="Reservation Confirmed"
    message=f"Your reservation for {book_title} has been confirmed."
    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [email],
        fail_silently=False,
    )
    
@shared_task
def send_reservation_expired_email(email,book_title):
    subject="Reservation Expired"
    message=f"Your reservation for {book_title} has expired."
    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [email],
        fail_silently=False,
    )
    
@shared_task
def send_borrowing_confirmation_email(email,book_title,due_date):
    subject="Book Borrowed Successfully"
    message=(
        f"You have successfully borrowed {book_title}.\n"
        f"Please return the book on or before {due_date}."
    )
    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [email],
        fail_silently=False,
    )

@shared_task
def send_due_date_reminder_email(email,book_title,due_date):
    subject="Book Return Reminder"
    message=(
        f"Reminder Your borrowed book '{book_title}' is due on {due_date}.\n"
        f"Please return the book {book_title}."
    )
    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [email],
        fail_silently=False,
    )
    
@shared_task
def send_due_date_reminders():
    tomorrow = timezone.now() + timedelta(days=1)
    borrowings=Borrowing.objects.filter(
        status="borrowed",
        due_date__date=tomorrow.date()
    ).select_related("member","book")
    for borrowing in borrowings:
        send_due_date_reminder_email.delay(
            borrowing.member.email,
            borrowing.book.title,
            borrowing.due_date
        )
        
@shared_task
def send_overdue_notification_email(email, book_title, due_date):
    subject="Overdue Book Notification"
    message=(
        f"Your borrowed book '{book_title}' was overdue on {due_date}.\n"
        f"Please return the book immediately."
    )
    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [email],
        fail_silently=False,
    )
    
@shared_task
def send_overdue_notifications():
    borrowings=Borrowing.objects.filter(
        status="overdue"
    ).select_related("member","book")
    for borrowing in borrowings:
        send_overdue_notification_email.delay(
            borrowing.member.email,
            borrowing.book.title,
            borrowing.due_date
        )
        
@shared_task
def expire_reservations_task():
    from reservations.utils import expire_old_reservations

    count=expire_old_reservations()
    return f"{count} reservations expired."

@shared_task
def mark_overdue_borrowings_task():
    from borrowings.utils import mark_overdue_borrowings

    count=mark_overdue_borrowings()
    return f"{count} borrowings marked as overdue."