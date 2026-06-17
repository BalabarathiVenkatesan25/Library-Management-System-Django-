from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import Group
from django.utils import timezone
from datetime import timedelta
from faker import Faker
from accounts.models import User
from books.models import Book
from .models import Borrowing

fake=Faker()

class BorrowingTests(TestCase):
    
    def  setUp(self):
        self.member_group=Group.objects.create(name="Member")
        self.librarian_group=Group.objects.create(name="Librarian")
        
        self.member=User.objects.create_user(
            username=fake.user_name(),
            email=fake.email(),
            password="password@123",
        )
        self.member.groups.add(self.member_group)
        
        librarian_username=fake.user_name()
        self.librarian=User.objects.create_user(
            username=librarian_username,
            email=f"{librarian_username}@library.com",
            password="password@123",
        )
        self.librarian.groups.add(self.librarian_group)
        
        self.book=Book.objects.create(
            title=fake.sentence(nb_words=3),
            author=fake.name(),
            genre="Fiction",
            description=fake.text(),
            isbn=fake.isbn13(separator=""),
            total_copies=10,
            available_copies=10
        )
        
        self.borrowing=Borrowing.objects.create(
            member=self.member,
            book=self.book,
            status="borrowed",
            due_date=timezone.now()+timedelta(days=7),
        )
        
    #Guest
    def test_guest_cannotview_borrowings(self):
        response=self.client.get(reverse("borrowings:borrowings_list"))
        self.assertEqual(response.status_code,302)
        
    def test_guest_cannotview_myborrowings(self):
        response=self.client.get(reverse("borrowings:my_borrowings"))
        self.assertEqual(response.status_code,302)
        
    #Member
    def test_member_canview_myborrowings(self):
        self.client.login(
            email=self.member.email,
            password="password@123"
        )
        response=self.client.get(reverse("borrowings:my_borrowings"))
        self.assertEqual(response.status_code,200)
        
    def test_member_cannotreturn_book(self):
        self.client.login(
            email=self.member.email,
            password="password@123"
        )
        response=self.client.post(reverse("borrowings:return_book",args=[self.borrowing.pk]))
        self.assertEqual(response.status_code,403)
        
    def test_myborrowings_ajax_works(self):
        self.client.login(
            email=self.member.email,
            password="password@123"
        )
        response=self.client.post(reverse("borrowings:my_borrowings_ajax"),
                              {
                                  "draw":1,
                                  "start":0,
                                  "length":10,
                              })
        self.assertEqual(response.status_code,200)
    
    #Librarian
    def test_librarian_canview_borrowings(self):
        self.client.login(
            email=self.librarian.email,
            password="password@123"
        )
        response=self.client.get(reverse("borrowings:borrowings_list"))
        self.assertEqual(response.status_code,200)

    def test_librarian_canreturn_book(self):
        self.client.login(
            email=self.librarian.email,
            password="password@123"
        )
        old_count=self.book.available_copies
        response=self.client.post(reverse("borrowings:return_book",args=[self.borrowing.pk]))
        self.assertEqual(response.status_code,200)
        self.borrowing.refresh_from_db()
        self.book.refresh_from_db()
        self.assertEqual(self.borrowing.status,"returned")
        self.assertEqual(self.book.available_copies,old_count+1)
        
    def test_borrowings_ajax_works_forlibrarian(self):
        self.client.login(
            email=self.librarian.email,
            password="password@123"
        )
        response=self.client.post(reverse("borrowings:borrowings_ajax"),
                              {
                                  "draw":1,
                                  "start":0,
                                  "length":10,
                              })
        self.assertEqual(response.status_code,200)
        
    #Overdue
    def test_overdueborrowing_markedoverdue(self):
        from borrowings.utils import mark_overdue_borrowings
        
        self.borrowing.due_date=timezone.now()-timedelta(days=1)
        self.borrowing.status="borrowed"
        self.borrowing.save()
        mark_overdue_borrowings()
        self.borrowing.refresh_from_db()
        self.assertEqual(self.borrowing.status,"overdue")