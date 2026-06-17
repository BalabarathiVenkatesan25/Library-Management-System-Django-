from django.urls import path
from .views import BorrowingListView,MyBorrowingListView,ReturnBookView,BorrowingAjaxDatatableView,MyBorrowingAjaxDatatableView, OverdueBorrowingListView, OverdueBorrowingAjaxDatatableView

app_name='borrowings'

urlpatterns=[
    path('my_borrowings/',MyBorrowingListView.as_view(),name='my_borrowings'),
    path('my_borrowings_ajax/',MyBorrowingAjaxDatatableView.as_view(),name='my_borrowings_ajax'),
    path('borrowings/',BorrowingListView.as_view(),name='borrowings_list'),
    path('borrowings_ajax/',BorrowingAjaxDatatableView.as_view(),name='borrowings_ajax'),
    path('return/<int:pk>/',ReturnBookView.as_view(),name='return_book'),
    path('overdue/',OverdueBorrowingListView.as_view(),name='overdue_borrowings'),
    path('overdue_ajax/',OverdueBorrowingAjaxDatatableView.as_view(),name='overdue_borrowings_ajax'),
]