from django.db import models
from datetime import timedelta
from django.utils import timezone
from django.conf import settings
from books.models import Book

class Borrowing(models.Model):
    
    status_choices=[
        ('borrowed','Borrowed'),
        ('returned','Returned'),
        ('overdue','Overdue'),
    ]
    
    member=models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='borrowings',
    )
    book=models.ForeignKey(
        Book,
        on_delete=models.CASCADE,
        related_name='borrowings',
    )
    borrowed_at=models.DateTimeField(
        auto_now_add=True,
    )
    due_date=models.DateTimeField()
    returned_at=models.DateTimeField(
        null=True,
        blank=True,
    )
    status=models.CharField(
        max_length=10,
        choices=status_choices,
        default='borrowed',
    )
    def save(self,*args,**kwargs):
        if not self.due_date:
            self.due_date=timezone.now()+timedelta(days=7)
        super().save(*args,**kwargs)

    def __str__(self):
        return f"{self.member} borrowed {self.book}"