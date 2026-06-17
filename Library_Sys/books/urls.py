from django.urls import path
from .views import BookListView,BookDetailView,BookCreateView,BookUpdateView,BookDeleteView, BookAjaxDatatableView

app_name='books'

urlpatterns=[
    path('',BookListView.as_view(),name='books_list'),
    path('ajax/',BookAjaxDatatableView.as_view(),name='books_ajax'),
    path('<int:pk>/',BookDetailView.as_view(),name='book_detail'),
    path('create/',BookCreateView.as_view(),name='book_create'),
    path('<int:pk>/update/',BookUpdateView.as_view(),name='book_update'),
    path('<int:pk>/delete/',BookDeleteView.as_view(),name='book_delete'),
]