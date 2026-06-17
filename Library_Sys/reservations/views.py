from accounts.mixins import MemberRequiredMixin, LibrarianRequiredMixin
from django.views import View
from django.contrib import messages
from django.db import transaction
from django.shortcuts import redirect, render
from django.utils import timezone
from datetime import datetime,timedelta
from books.models import Book
from .models import Reservation
from django.views.generic import ListView
from ajax_datatable.views import AjaxDatatableView
from django.urls import reverse
from borrowings.models import Borrowing
from django.core.exceptions import ValidationError
from borrowings.forms import BorrowingDurationForm
from notifications.tasks import send_reservation_confirmation_email,send_borrowing_confirmation_email
from django.http import JsonResponse

class CreateReservationView(MemberRequiredMixin, View):
    def post(self,request,pk):
        with transaction.atomic():
            book=Book.objects.select_for_update().get(pk=pk)
            already_reserved=Reservation.objects.filter(
                member=request.user,
                book=book,
                status="active"
            ).exists()
            
            if already_reserved:
                return JsonResponse({
                    "success":False,
                    "message":"You have already reserved this book"
                },status=400)
            
            if book.available_copies<=0:
                return JsonResponse({
                    "success":False,
                    "message":"Book is not available"
                },status=400)
                
            Reservation.objects.create(
                member=request.user,
                book=book,
            )
            send_reservation_confirmation_email.delay(
                request.user.email,
                book.title
            )
            book.available_copies-=1
            book.save()
            
            transaction.on_commit(
                lambda:send_reservation_confirmation_email.delay(
                    request.user.email,
                    book.title
                    )
                )
            
        return JsonResponse({
            "success":True,
            "message":"Book reserved successfully"
        })
    
class MyReservationListView(MemberRequiredMixin, ListView):
    model=Reservation
    template_name="reservations/my_reservations.html"
    context_object_name="reservations"
    
    def get_queryset(self):
        reservations=Reservation.objects.filter(
            member=self.request.user
        )
        for reservation in reservations:
            if(reservation.status=="active" and reservation.expires_at < timezone.now()):
                reservation.status="expired"
                reservation.save()
                book=reservation.book
                book.available_copies+=1
                book.save()
        return reservations.select_related("book").order_by("-reserved_at")

class MyReservationAjaxDatatableView(MemberRequiredMixin, AjaxDatatableView):
    model=Reservation
    title="My Reservations"
    initial_order=[["reserved_at","desc"]]
    
    column_defs=[
        {"name":"book","title":"Book","searchable":True,"orderable":False},
        {"name":"status","title":"Status","searchable":True,"orderable":False},
        {"name":"reserved_at","title":"Reserved At","searchable":True,"orderable":True},
        {"name":"expires_at","title":"Expires At","searchable":True,"orderable":False},
        {"name":"actions","title":"Actions","searchable":False,"orderable":False},
    ]
    
    def get_initial_queryset(self,request=None):
        return Reservation.objects.filter(member=self.request.user).select_related("book").order_by("-reserved_at")
    
    def customize_row(self,row,obj):
        row["book"]=obj.book.title
        if obj.status == "active":
            row["status"]='<span class="badge bg-success">Active</span>'
        elif obj.status == "expired":
            row["status"]='<span class="badge bg-warning">Expired</span>'
        elif obj.status == "cancelled":
            row["status"]='<span class="badge bg-danger">Cancelled</span>'
        elif obj.status == "completed":
            row["status"]='<span class="badge bg-secondary">Completed</span>'
        
        if obj.status=="active":
            row["actions"]=f'''
            <button type="button"
            class="btn btn-danger btn-sm cancel-btn"
            data-url="{reverse("reservations:cancel_reservation",args=[obj.pk])}">
            Cancel
            </button>
            '''
        else:
            row["actions"]="-"

class CancelReservationView(MemberRequiredMixin, View):
    def post(self,request,pk):
        reservation=Reservation.objects.get(
            pk=pk,
            member=request.user,
            status="active"
        )
        reservation.status="cancelled"
        reservation.save()
        book=reservation.book
        book.available_copies+=1
        book.save()
        messages.success(request,"Reservation cancelled successfully")
        return redirect("reservations:my_reservations")
    
class ActiveReservationListView(LibrarianRequiredMixin, ListView):
    model=Reservation
    template_name="reservations/active_reservations.html"
    context_object_name="reservations"
    
    def get_queryset(self):
        return Reservation.objects.filter(status="active").select_related("member","book").order_by("-reserved_at")
    
class ActiveReservationAjaxDatatableView(LibrarianRequiredMixin, AjaxDatatableView):
    model=Reservation
    title="Active Reservations"
    initial_order=[["reserved_at","desc"]]
    
    column_defs=[
        {"name":"member","title":"Member","searchable":True,"orderable":False},
        {"name":"book","title":"Book","searchable":True,"orderable":False},
        {"name":"reserved_at","title":"Reserved At","searchable":True,"orderable":True},
        {"name":"expires_at","title":"Expires At","searchable":True,"orderable":False},
        {"name":"status","title":"Status","searchable":True,"orderable":False},
        {"name":"actions","title":"Actions","searchable":False,"orderable":False},
    ]
    
    def get_initial_queryset(self,request=None):
        return Reservation.objects.filter(status="active").select_related("member","book").order_by("-reserved_at")
    
    def customize_row(self,row,obj):
        row["member"]=obj.member.username
        row["book"]=obj.book.title
        row["status"]='<span class="badge bg-success">Active</span>'
        row["actions"]=f'''
        <button type="button" class="btn btn-success btn-sm complete-btn" data-url="{reverse("reservations:complete_reservation",args=[obj.pk])}">Complete</button>
        
        <button type="button"
            class="btn btn-danger btn-sm cancel-btn"
            data-url="{reverse("reservations:cancel_reservation",args=[obj.pk])}">
            Cancel
            </button>
        '''
        
    
class CompleteReservationView(LibrarianRequiredMixin, View):
    template_name="reservations/complete_reservation.html"
    def get(self,request,pk):
        form=BorrowingDurationForm()
        return render(
            request,
            self.template_name,
            {"form":form}
        )
    def post(self,request,pk):
        reservation=Reservation.objects.filter(
            pk=pk,
            status="active"
        ).first()
        if not reservation:
            return JsonResponse(
                {
                    "error":"Reservation already completed"
                },
                status=400
            )
        form=BorrowingDurationForm(request.POST)
        if form.is_valid():
            duration=form.cleaned_data["duration"]
            custom_due_date=form.cleaned_data["custom_due_date"]
            if custom_due_date:
                due_date=timezone.make_aware(
                    datetime.combine(
                        custom_due_date,
                        datetime.max.time()
                    )
                )
            else:
                days=int(duration)
                due_date=timezone.now()+timedelta(
                    days=days
                )
                
            borrowing=Borrowing.objects.create(
                member=reservation.member,
                book=reservation.book,
                due_date=due_date
            )
            reservation.status="completed"
            reservation.save()
            transaction.on_commit(
                lambda: send_borrowing_confirmation_email.delay(
                    reservation.member.email,
                    reservation.book.title,
                    borrowing.due_date
                )
            )
            
            messages.success(request,"Book issued and Reservation completed successfully")
            if request.headers.get("x-requested-with")=="XMLHttpRequest":
                return JsonResponse({"success":True})
            return redirect("reservations:active_reservations")
        return render(request,self.template_name,{"form": form},status=400)
    
class LibrarianCancelReservationView(LibrarianRequiredMixin, View):
    def post(self,request,pk):
        reservation=Reservation.objects.get(
            pk=pk,
            status="active"
        )
        reservation.status="cancelled"
        reservation.save()
        book=reservation.book
        book.available_copies+=1
        book.save()
        messages.success(request,"Reservation cancelled successfully")
        return redirect("reservations:active_reservations")