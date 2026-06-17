from  django.db import transaction
from .models import Reservation
from django.utils import timezone

def expire_old_reservations():
    expired_reservations=(Reservation.objects
    .select_for_update()
    .filter(
        status="active",
        expires_at__lt=timezone.now()
    )
    )
    count=0
    with transaction.atomic():
        for reservation in expired_reservations.select_for_update():
            reservation.status="expired"
            reservation.save()

            book=reservation.book
            book.available_copies+=1
            book.save()
            
            from notifications.tasks import send_reservation_expired_email
            send_reservation_expired_email.delay(
                reservation.member.email,
                reservation.book.title
            )
            count+=1
            
    return count