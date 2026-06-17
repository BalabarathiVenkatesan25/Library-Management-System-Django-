from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import Group
from unittest.mock import patch
from faker import Faker
from accounts.models import User
from books.models import Book
from .models import Reservation
from borrowings.models import Borrowing

fake=Faker()

class ReservationTests(TestCase):
    
    def setUp(self):
        self.member_group=Group.objects.create(name="Member")
        self.librarian_group=Group.objects.create(name="Librarian")
        
        self.member=User.objects.create_user(
            username=fake.user_name(),
            email=fake.email(),
            password="password@123"
        )
        self.member.groups.add(self.member_group)
        
        librarian_username=fake.user_name()
        self.librarian=User.objects.create_user(
            username=librarian_username,
            email=f"{librarian_username}@library.com",
            password="password@123"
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
        
    #Member
    @patch("notifications.tasks.send_reservation_confirmation_email.delay")
    def test_member_canreserve_availablebook(self,mock_email):
        self.client.login(
            email=self.member.email,
            password="password@123"
        )
        response=self.client.post(
            reverse(
                "reservations:create_reservation",
                args=[self.book.pk]
            )
        )
        self.assertIn(response.status_code,[200,302])
        self.assertTrue(
            Reservation.objects.filter(
                member=self.member,
                book=self.book,
                status="active"
            ).exists()
        )
    
    @patch("notifications.tasks.send_reservation_confirmation_email.delay")
    def test_availablecopies_decrease_after_reservation(self,mock_email):
        self.client.login(
            email=self.member.email,
            password="password@123"
        )
        old_count=self.book.available_copies
        self.client.post(
            reverse(
                "reservations:create_reservation",
                args=[self.book.pk]
            )
        )
        self.book.refresh_from_db()
        self.assertEqual(self.book.available_copies,old_count-1)
        
    @patch("notifications.tasks.send_reservation_confirmation_email.delay")
    def test_cannotreserve_samebooktwice(self,mock_email):
        self.client.login(
            email=self.member.email,
            password="password@123"
        )
        self.client.post(
            reverse(
                "reservations:create_reservation",
                args=[self.book.pk]
            )
        )
        self.client.post(
            reverse(
                "reservations:create_reservation",
                args=[self.book.pk]
            )
        )
        reservations=Reservation.objects.filter(
            member=self.member,
            book=self.book,
        )
        self.assertEqual(reservations.count(),1)
       
    @patch("notifications.tasks.send_reservation_confirmation_email.delay") 
    def test_member_cannotreserve_unavailablebook(self,mock_email):
        self.client.login(
            email=self.member.email,
            password="password@123"
        )
        self.book.available_copies=0
        self.book.save()
        response=self.client.post(
            reverse(
                "reservations:create_reservation",
                args=[self.book.pk]
            )
        )
        self.assertFalse(
            Reservation.objects.filter(
                member=self.member,
                book=self.book,
                status="active"
            ).exists()
        )
        
    def test_member_canview_myreservations(self):
        Reservation.objects.create(
            member=self.member,
            book=self.book,
            status="active"
        )
        self.client.login(
            email=self.member.email,
            password="password@123"
        )
        response=self.client.get(
            reverse("reservations:my_reservations")
            )
        self.assertEqual(response.status_code,200)
        
    def test_member_cannot_access_activereservations(self):
        self.client.login(
            email=self.member.email,
            password="password@123"
        )
        response=self.client.get(
            reverse("reservations:active_reservations")
        )
        self.assertNotEqual(response.status_code,200)
        
    def test_member_cancancel_reservation(self):
        reservation=Reservation.objects.create(
            member=self.member,
            book=self.book,
            status="active"
        )
        old_count=self.book.available_copies
        self.client.login(
            email=self.member.email,
            password="password@123"
        )
        response=self.client.post(
            reverse(
                "reservations:cancel_reservation",
                args=[reservation.pk]
            )
        )
        reservation.refresh_from_db()
        self.book.refresh_from_db()
        self.assertEqual(reservation.status,"cancelled")
        self.assertEqual(self.book.available_copies,old_count+1)
        
    #Librarian
    def test_librarian_canaccess_activereservations(self):
        self.client.login(
            email=self.librarian.email,
            password="password@123"
        )
        response=self.client.get(
            reverse("reservations:active_reservations")
        )
        self.assertEqual(response.status_code,200)
        
    @patch("notifications.tasks.send_borrowing_confirmation_email.delay")
    def test_librarian_cancomplete_reservation(self,mock_email):
        from borrowings.models import Borrowing
        reservation=Reservation.objects.create(
            member=self.member,
            book=self.book,
            status="active"
        )
        self.client.login(
            email=self.librarian.email,
            password="password@123"
        )
        response=self.client.post(
            reverse(
                "reservations:complete_reservation",
                args=[reservation.pk]
            ),
            {
                "duration":"7",
                "custom_due_date":""
            }
        )
        self.assertIn(response.status_code,[200,302])
        reservation.refresh_from_db()
        self.assertEqual(reservation.status,"completed")
        self.assertTrue(
            Borrowing.objects.filter(
                member=self.member,
                book=self.book
            ).exists()
        )
        
    def test_librarian_cancancel_reservation(self):
        reservation=Reservation.objects.create(
            member=self.member,
            book=self.book,
            status="active"
        )
        self.client.login(
            email=self.librarian.email,
            password="password@123"
        )
        response=self.client.post(
            reverse(
                "reservations:librarian_cancel_reservation",
                args=[reservation.pk]
            ),
        )
        reservation.refresh_from_db()
        self.assertEqual(reservation.status,"cancelled")