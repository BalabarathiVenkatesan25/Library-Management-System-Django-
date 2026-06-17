from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import Group
from django.utils import timezone
from datetime import timedelta
from faker import Faker
from accounts.models import User
from books.models import Book
from borrowings.models import Borrowing
from reservations.models import Reservation

fake=Faker()

class ReportTests(TestCase):
    
    def setUp(self):
        self.admin_group=Group.objects.create(name="Admin")
        self.member_group=Group.objects.create(name="Member")
        self.librarian_group=Group.objects.create(name="Librarian")
        
        self.admin=User.objects.create_user(
            username=fake.user_name(),
            email=fake.email(),
            password="password@123",
        )
        self.admin.groups.add(self.admin_group)
        
        self.member=User.objects.create_user(
            username=fake.user_name(),
            email=fake.email(),
            password="password@123",
        )
        self.member.groups.add(self.member_group)
        
        self.book=Book.objects.create(
            title=fake.sentence(nb_words=3),
            author=fake.name(),
            genre="Fiction",
            description=fake.text(),
            isbn=fake.isbn13(separator=""),
            total_copies=10,
            available_copies=10
        )
        
        self.reservation=Reservation.objects.create(
            member=self.member,
            book=self.book,
            status="active"
        )
        self.borrowing=Borrowing.objects.create(
            member=self.member,
            book=self.book,
            status="overdue",
            due_date=timezone.now()-timedelta(days=7)
        )
        
    def login_admin(self):
        self.client.login(
            email=self.admin.email,
            password="password@123"
        )
    
    def test_admin_canview_summaryreport(self):
        self.login_admin()
        response=self.client.get(reverse("reports:summary_report"))
        self.assertEqual(response.status_code,200)
        
    def test_admin_canview_reservation_borrowings_report(self):
        self.login_admin()
        response=self.client.get(reverse("reports:reservation_borrowing_report"))
        self.assertEqual(response.status_code,200)
    
    def test_date_filter_works_in_reservation_borrowings_report(self):
        self.login_admin()
        today=timezone.now().date()
        response=self.client.get(reverse("reports:reservation_borrowing_report"),{"start_date":today,"end_date":today})
        self.assertEqual(response.status_code,200)
        
    def test_admin_canview_overdue_report(self):
        self.login_admin()
        response=self.client.get(reverse("reports:overdue_report"))
        self.assertEqual(response.status_code,200)
        
    def  test_overdue_ajax_returns_success(self):
        self.login_admin()
        response=self.client.post(reverse("reports:overdue_ajax"),
                                  {
                                      "draw":1,
                                      "start":0,
                                      "length":10
                                  })
        self.assertEqual(response.status_code,200)
        
    def  test_admin_canview_bookutilization_report(self):
        self.login_admin()
        response=self.client.get(reverse("reports:book_utilization_report"))
        self.assertEqual(response.status_code,200)
    
    def  test_book_usedcopies_are_calculated_correctly(self):
        self.login_admin()
        response=self.client.get(reverse("reports:book_utilization_report"))
        book=response.context["book_utilization"].first()
        self.assertEqual(book.used_copies,0)
        
    def test_member_cannot_access_reports(self):
        self.client.login(
            email=self.member.email,
            password="password@123"
        )
        response=self.client.get(reverse("reports:summary_report"))
        self.assertEqual(response.status_code,403)