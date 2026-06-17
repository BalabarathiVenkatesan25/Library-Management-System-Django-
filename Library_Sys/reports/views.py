from django.views.generic import TemplateView
from django.db.models import Count
from django.db.models.functions import TruncDate
from accounts.mixins import AdminRequiredMixin
from reservations.models import Reservation
from borrowings.models import Borrowing
from books.models import Book
from django.utils.dateparse import parse_date
from django.db.models import F,ExpressionWrapper,IntegerField
from ajax_datatable.views import AjaxDatatableView

class SummaryReportView(AdminRequiredMixin, TemplateView):
    template_name='reports/summary_report.html'
    def get_context_data(self, **kwargs):
        context=super().get_context_data(**kwargs)
        context["total_books"]=Book.objects.count()
        context["total_reservations"]=Reservation.objects.count()
        context["total_borrowings"]=Borrowing.objects.count()
        context["total_overdue"]=Borrowing.objects.filter(status="overdue").count()
        return context

class ReservationBorrowingReportView(AdminRequiredMixin, TemplateView):
    template_name='reports/reservation_borrowing_report.html'
    def get_context_data(self, **kwargs):
        context=super().get_context_data(**kwargs)
        start_date=self.request.GET.get("start_date")
        end_date=self.request.GET.get("end_date")
        
        reservations=Reservation.objects.all()
        borrowings=Borrowing.objects.all()
        
        if start_date:
            reservations=reservations.filter(
                reserved_at__date__gte=parse_date(start_date)
            )
            borrowings=borrowings.filter(
                borrowed_at__date__gte=parse_date(start_date)
            )
            
        if end_date:
            reservations=reservations.filter(
                reserved_at__date__lte=parse_date(end_date)
            )
            borrowings=borrowings.filter(
                borrowed_at__date__lte=parse_date(end_date)   
            )
            
        context["reservations_per_day"]=(
            reservations
            .annotate(day=TruncDate("reserved_at"))
            .values("day")
            .annotate(total=Count("id"))
            .order_by("-day")
        )
        
        context["borrowings_per_day"]=(
            borrowings
            .annotate(day=TruncDate("borrowed_at"))
            .values("day")
            .annotate(total=Count("id"))
            .order_by("-day")
        )
        return context

class OverdueSummaryAjaxDatatableView(AdminRequiredMixin,AjaxDatatableView):
    model=Borrowing
    title="Overdue Summary"
    initial_order=[["due_date","desc"]]
    column_defs=[
        {"name":"member","title":"Member","searchable":True,"orderable":False},
        {"name":"book","title":"Book","searchable":True,"orderable":False},
        {"name":"due_date","title":"Due Date","searchable":False,"orderable":True},
        {"name":"status","title":"Status","searchable":True,"orderable":False},
    ]
    def  get_initial_queryset(self,request=None):
        return Borrowing.objects.filter(status="overdue").select_related("member","book").order_by("-due_date")
    
    def  customize_row(self,row,obj):
        row["member"]=(
            obj.member.get_full_name()
            or
            obj.member.username
        )
        row["book"]=obj.book.title
        row["status"]='''
        <span class="badge bg-warning">
            Overdue
        </span>
        '''
        
class OverdueReportView(AdminRequiredMixin, TemplateView):
    template_name='reports/overdue_report.html'
    def get_context_data(self, **kwargs):
        context=super().get_context_data(**kwargs)
        context["overdue_summary"]=Borrowing.objects.filter(
            status="overdue"
        ).select_related("member","book").order_by("-due_date")
        return context
    
class BookUtilizationReportView(AdminRequiredMixin, TemplateView):
    template_name='reports/book_utilization.html'
    def get_context_data(self, **kwargs):
        context=super().get_context_data(**kwargs)
        context["book_utilization"]=Book.objects.annotate(
            used_copies=ExpressionWrapper(
                F("total_copies")-F("available_copies"),
                output_field=IntegerField()
            )
        )
        return context
    
class BookUtilizationAjaxDatatableView(AdminRequiredMixin, AjaxDatatableView):
    model=Book
    title="Book Utilization"
    initial_order=[["title","asc"]]
    column_defs=[
        {"name":"title","title":"Title","searchable":True,"orderable":True},
        {"name":"total_copies","title":"Total Copies","searchable":False,"orderable":False},
        {"name":"available_copies","title":"Available Copies","searchable":False,"orderable":False},
        {"name":"used_copies","title":"Used Copies","searchable":False,"orderable":False},
    ]
    def  get_initial_queryset(self,request=None):
        return Book.objects.annotate(
            used_copies=ExpressionWrapper(
                F("total_copies")-F("available_copies"),
                output_field=IntegerField()
            )
        ).order_by("title")
        
    def  customize_row(self,row,obj):
        row["used_copies"]=f'''
        <span class="badge bg-secondary">
            {obj.used_copies}
        </span>
        '''