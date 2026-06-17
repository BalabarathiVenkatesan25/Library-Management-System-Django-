from django.urls import path
from .views import RegisterView,CustomLoginView
from .views import AdminDashboardView,LibrarianDashboardView,MemberDashboardView
from django.contrib.auth.views import LogoutView


urlpatterns=[
    path('register/',RegisterView.as_view(),name='register'),
    path('',CustomLoginView.as_view(),name='login'),
    path('logout/',LogoutView.as_view(),name='logout'),
    path('admin_dashboard/',AdminDashboardView.as_view(),name='admin_dashboard'),
    path('librarian_dashboard/',LibrarianDashboardView.as_view(),name='librarian_dashboard'),
    path('member_dashboard/',MemberDashboardView.as_view(),name='member_dashboard'),
]