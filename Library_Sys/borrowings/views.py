from django.views import View
from django.views.generic import ListView
from accounts.mixins import MemberRequiredMixin, LibrarianRequiredMixin
from .models import Borrowing
from django.contrib import messages
from django.shortcuts import redirect
from django.utils import timezone
from .utils import mark_overdue_borrowings
from ajax_datatable.views import AjaxDatatableView
from django.urls import reverse
from django.http import JsonResponse

class MyBorrowingListView(MemberRequiredMixin,ListView):
    model=Borrowing
    template_name="borrowings/my_borrowings.html"
    context_object_name="borrowings"
    
    def get_queryset(self):
        mark_overdue_borrowings()
        return Borrowing.objects.filter(
            member=self.request.user
        ).select_related("book").order_by("-borrowed_at")

class MyBorrowingAjaxDatatableView(MemberRequiredMixin,AjaxDatatableView):
    model=Borrowing
    title="My Borrowings"
    initial_order=[["borrowed_at","desc"]]
    column_defs=[
        {"name":"book","title":"Book","searchable":True,"orderable":False},
        {"name":"borrowed_at","title":"Borrowed At","searchable":False,"orderable":True},
        {"name":"due_date","title":"Due Date","searchable":False,"orderable":True},
        {"name":"status","title":"Status","searchable":True,"orderable":False},
    ]

    def get_initial_queryset(self,request=None):
        mark_overdue_borrowings()
        return Borrowing.objects.filter(
            member=self.request.user
        ).select_related("book").order_by("-borrowed_at")
        
    def customize_row(self,row,obj):
        row["book"]=obj.book.title
        if  obj.status == "borrowed":
            row["status"]='<span class="badge bg-success">Borrowed</span>'
        elif obj.status == "overdue":
            row["status"]='<span class="badge bg-warning">Overdue</span>'
        elif obj.status == "returned":
            row["status"]='<span class="badge bg-secondary">Returned</span>'
            
class BorrowingListView(LibrarianRequiredMixin,ListView):
    model=Borrowing
    template_name="borrowings/borrowings_list.html"
    context_object_name="borrowings"
    
    def get_queryset(self):
        mark_overdue_borrowings()
        return Borrowing.objects.filter(status__in=["borrowed","overdue"]).select_related("member","book").order_by("-borrowed_at")
    
class BorrowingAjaxDatatableView(LibrarianRequiredMixin,AjaxDatatableView):
    model=Borrowing
    title="Borrowings"
    initial_order=[["borrowed_at","desc"]]
    
    column_defs=[
        {"name":"member","title":"Member","searchable":True,"orderable":False},
        {"name":"book","title":"Book","searchable":True,"orderable":False},
        {"name":"borrowed_at","title":"Borrowed At","searchable":False,"orderable":True},
        {"name":"due_date","title":"Due Date","searchable":False,"orderable":True},
        {"name":"status","title":"Status","searchable":True,"orderable":False},
        {"name":"actions","title":"Actions","searchable":False,"orderable":False},
    ]
    
    def get_initial_queryset(self,request=None):
        mark_overdue_borrowings()
        return Borrowing.objects.filter(status__in=["borrowed","overdue"]).select_related("member","book").order_by("-borrowed_at")
    
    def customize_row(self,row,obj):
        row["member"]=(
            obj.member.get_full_name() 
            or
            obj.member.username
        )
        row["book"]=obj.book.title
        if  obj.status == "borrowed":
            row["status"]='<span class="badge bg-success">Borrowed</span>'
        elif obj.status == "overdue":
            row["status"]='<span class="badge bg-warning">Overdue</span>'
        elif obj.status == "returned":
            row["status"]='<span class="badge bg-secondary">Returned</span>'
        
        row['actions']=f'''
        <button type="button" class="btn btn-warning btn-sm return-btn" data-url="{reverse("borrowings:return_book",args=[obj.pk])}">
            Return
        </button>
        '''
class ReturnBookView(LibrarianRequiredMixin,View):
    def post(self,request,pk):
        borrowing=Borrowing.objects.filter(
            pk=pk,
            status__in=["borrowed","overdue"]
        ).first()
        if not borrowing:
            return JsonResponse({
                "error":"Book already returned"
            },status=400)
        borrowing.status="returned"
        borrowing.returned_at=timezone.now()
        borrowing.save()
        book=borrowing.book
        book.available_copies+=1
        book.save()
        return JsonResponse({
            "success":True,
            "message":"Book returned successfully"
        })
    
class OverdueBorrowingListView(LibrarianRequiredMixin,ListView):
    model=Borrowing
    template_name="borrowings/overdue_borrowings.html"
    context_object_name="borrowings"
    
    def get_queryset(self):
        mark_overdue_borrowings()
        return Borrowing.objects.filter(status="overdue").select_related("member","book").order_by("due_date")
    
class OverdueBorrowingAjaxDatatableView(LibrarianRequiredMixin,AjaxDatatableView):
    model=Borrowing
    title="Overdue Borrowings"
    initial_order=[["due_date","asc"]]
    
    column_defs=[
        {"name":"member","title":"Member","searchable":True,"orderable":False},
        {"name":"book","title":"Book","searchable":True,"orderable":False},
        {"name":"borrowed_at","title":"Borrowed At","searchable":False,"orderable":True},
        {"name":"due_date","title":"Due Date","searchable":False,"orderable":True},
        {"name":"status","title":"Status","searchable":True,"orderable":False},
    ]
    
    def get_initial_queryset(self,request=None):
        mark_overdue_borrowings()
        return Borrowing.objects.filter(status="overdue").select_related("member","book").order_by("due_date")
    
    def customize_row(self,row,obj):
        row["member"]=(
            obj.member.get_full_name() 
            or
            obj.member.username
        )
        row["book"]=obj.book.title
        row["status"]='<span class="badge bg-danger">Overdue</span>'