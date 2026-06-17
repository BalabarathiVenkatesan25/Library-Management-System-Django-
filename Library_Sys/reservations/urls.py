from django.urls import path
from .views import CreateReservationView, MyReservationListView, CancelReservationView, ActiveReservationListView, CompleteReservationView, LibrarianCancelReservationView, MyReservationAjaxDatatableView, ActiveReservationAjaxDatatableView

app_name='reservations'

urlpatterns=[
    path('create/<int:pk>/',CreateReservationView.as_view(),name='create_reservation'),
    
    path('my_reservations/',MyReservationListView.as_view(),name='my_reservations'),
    path('my_reservations_ajax/',MyReservationAjaxDatatableView.as_view(),name='my_reservations_ajax'),
    
    path('cancel/<int:pk>/',CancelReservationView.as_view(),name='cancel_reservation'),
    
    path('active_reservations/',ActiveReservationListView.as_view(),name='active_reservations'),
    path('active_reservations_ajax/',ActiveReservationAjaxDatatableView.as_view(),name='active_reservations_ajax'),
    
    path('complete/<int:pk>/',CompleteReservationView.as_view(),name='complete_reservation'),
    
    path('librarian_cancel/<int:pk>/',LibrarianCancelReservationView.as_view(),name='librarian_cancel_reservation'),
]