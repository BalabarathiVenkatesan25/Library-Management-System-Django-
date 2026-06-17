from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import Group
from django.db import IntegrityError
from faker import Faker
from accounts.models import User
from .models import Book

fake=Faker()

class BookTests(TestCase):
    
    def setUp(self):
        self.member_group=Group.objects.create(name="Member")
        self.librarian_group=Group.objects.create(name="Librarian")
        self.admin_group=Group.objects.create(name="Admin")
        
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
        
    #Guest
    def test_guest_cannotcreate_book(self):
        response=self.client.get(reverse("books:book_create"))
        self.assertNotEqual(response.status_code,200)
     
    #Member
    def test_member_canview_booklist(self):
        self.client.login(
            email=self.member.email,
            password="password@123"
        )
        response=self.client.get(reverse("books:books_list"))
        self.assertEqual(response.status_code,200)
        
    def test_member_canview_bookdetail(self):
        self.client.login(
            email=self.member.email,
            password="password@123"
        )
        response=self.client.get(reverse("books:book_detail",args=[self.book.pk]))
        self.assertEqual(response.status_code,200)
        self.assertContains(response,self.book.title)
        
    def test_member_cannotcreate_book(self):
        self.client.login(
            email=self.member.email,
            password="password@123"
        )
        response=self.client.get(reverse("books:book_create"))
        self.assertNotEqual(response.status_code,200)
        
    def test_member_cannotupdate_book(self):
        self.client.login(
            email=self.member.email,
            password="password@123"
        )
        response=self.client.post(
            reverse("books:book_update",args=[self.book.pk]),
            {
                "title":"Updated Title",
                "author":self.book.author,
                "genre":self.book.genre,
                "description":self.book.description,
                "isbn":self.book.isbn,
                "total_copies":self.book.total_copies,
                "available_copies":self.book.available_copies,
            }
        )
        self.book.refresh_from_db()
        self.assertNotEqual(self.book.title,"Updated Title")
        
    def test_member_cannotdelete_book(self):
        self.client.login(
            email=self.member.email,
            password="password@123"
        )
        response=self.client.post(reverse("books:book_delete",args=[self.book.pk]))
        self.assertTrue(
            Book.objects.filter(pk=self.book.pk).exists()
        )
    
    #Librarian
    def test_librarian_cancreate_book(self):
        self.client.login(
            email=self.librarian.email,
            password="password@123"
        )
        data={
            "title":fake.sentence(nb_words=3),
            "author":fake.name(),
            "genre":"Fiction",
            "description":fake.text(),
            "isbn":fake.isbn13(separator=""),
            "total_copies":10,
            "available_copies":10,
        }
        response=self.client.post(reverse("books:book_create"),data)
        self.assertEqual(response.status_code,302)
        self.assertTrue(
            Book.objects.filter(
                title=data["title"]
            ).exists()
        )
    
    def test_librarian_canupdate_book(self):
        self.client.login(
            email=self.librarian.email,
            password="password@123"
        )
        response=self.client.post(
            reverse("books:book_update",args=[self.book.pk]),
            {
                "title":"Updated Title",
                "author":self.book.author,
                "genre":self.book.genre,
                "description":self.book.description,
                "isbn":self.book.isbn,
                "total_copies":self.book.total_copies,
                "available_copies":self.book.available_copies,
            }
        )
        self.book.refresh_from_db()
        self.assertEqual(self.book.title,"Updated Title")
    
    def test_librarian_candelete_book(self):
        self.client.login(
            email=self.librarian.email,
            password="password@123"
        )
        response=self.client.post(reverse("books:book_delete",args=[self.book.pk]))
        self.assertFalse(
            Book.objects.filter(pk=self.book.pk).exists()
        )
        
    def test_librarian_canview_bookdetail(self):
        self.client.login(
            email=self.librarian.email,
            password="password@123"
        )
        response=self.client.get(reverse("books:book_detail",args=[self.book.pk]))
        self.assertEqual(response.status_code,200)
        self.assertContains(response,self.book.title)
        
    #Books
    def test_book_cannothave_duplicateisbn(self):
        with self.assertRaises(IntegrityError):
            Book.objects.create(
                title=fake.sentence(nb_words=3),
                author=fake.name(),
                genre="Fiction",
                description=fake.text(),
                isbn=self.book.isbn,
                total_copies=10,
                available_copies=10
            )
            
    def test_book_outofstock_whenavailablecopieszero(self):
        self.book.available_copies=0
        self.book.save()
        self.assertEqual(self.book.available_copies,0)
        
    def test_ajaxbooklist_works(self):
        self.client.login(
            email=self.member.email,
            password="password@123"
        )
        response=self.client.post(reverse("books:books_ajax"),
                                  {
                                      "draw":1,
                                      "start":0,
                                      "length":10,
                                  })
        self.assertEqual(response.status_code,200)