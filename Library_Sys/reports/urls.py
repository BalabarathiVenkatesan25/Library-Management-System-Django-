from django.urls import path
from .views import SummaryReportView,ReservationBorrowingReportView, OverdueReportView,BookUtilizationReportView,OverdueSummaryAjaxDatatableView , BookUtilizationAjaxDatatableView

app_name='reports'

urlpatterns=[
    # path('',ReportsDashboardView.as_view(),name='reports_dashboard'),
    path('overdue_summary_ajax/',OverdueSummaryAjaxDatatableView.as_view(),name='overdue_ajax'),
    path('summary/',SummaryReportView.as_view(),name="summary_report"),
    path('reservation-borrowing/',ReservationBorrowingReportView.as_view(),name="reservation_borrowing_report"),
    path('overdue/',OverdueReportView.as_view(),name="overdue_report"),
    path('book-utilization/',BookUtilizationReportView.as_view(),name="book_utilization_report"),
    path('book_utilization_ajax/',BookUtilizationAjaxDatatableView.as_view(),name='book_utilization_ajax'),
]