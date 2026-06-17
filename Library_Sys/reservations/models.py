from django.db import models
from django.utils import timezone
from datetime import timedelta
from django.conf import settings
from books.models import Book

class Reservation(models.Model):
    status_choices=[
        ('active','Active'),
        ('expired','Expired'),
        ('cancelled','Cancelled'),
        ('completed','Completed')
    ]
    
    member=models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='reservations',
    )
    
    book=models.ForeignKey(
        Book,
        on_delete=models.CASCADE,
        related_name='reservations',
    )
    
    status=models.CharField(
        max_length=10,
        choices=status_choices,
        default='active',
    )
    
    reserved_at=models.DateTimeField(
        auto_now_add=True,
    )
    
    expires_at=models.DateTimeField()
    
    def save(self,*args,**kwargs):
        if not self.expires_at:
            self.expires_at=timezone.now()+timedelta(hours=24)
            
        super().save(*args,**kwargs)
        
    def __str__(self):
        return f"{self.member} reserved {self.book}"