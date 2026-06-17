from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import Group
from accounts.models import User
from django.core.management import call_command
from faker import Faker

fake=Faker()

class AccountsTest(TestCase):
    def setUp(self):
        Group.objects.create(name="Admin")
        Group.objects.create(name="Librarian")
        Group.objects.create(name="Member")
        
    def test_member_registeration(self):
        username=fake.user_name()
        email=fake.email()
        
        response=self.client.post(
            reverse("register"),
            {
                "username":username,
                "email":email,
                "password1":"password@123",
                "password2":"password@123",
                "role":"Member",
            }
        )
        self.assertEqual(response.status_code,302)
        self.assertTrue(
            User.objects.filter(
                username=username
            ).exists()
        )
    
    def test_librarian_registeration(self):
        username=fake.user_name()
        email=f"{username}@library.com"
        
        response=self.client.post(
            reverse("register"),
            {
                "username":username,
                "email":email,
                "password1":"password@123",
                "password2":"password@123",
                "role":"Librarian",
            }
        )
        self.assertEqual(response.status_code,302)
        self.assertTrue(
            User.objects.filter(
                username=username
            ).exists()
        )
    
    def  test_librarian_cannot_register_with_normalmail(self):
        username=fake.user_name()
        email=fake.email()
        
        response=self.client.post(
            reverse("register"),
            {
                "username":username,
                "email":email,
                "password1":"password@123",
                "password2":"password@123",
                "role":"Librarian",
            }
        )
        self.assertEqual(response.status_code,200)
        self.assertFalse(
            User.objects.filter(
                username=username
            ).exists()
        )
        
    def test_user_canlogin(self):
        username=fake.user_name()
        email=fake.email()
        
        user=User.objects.create_user(
            username=username,
            email=email,
            password="password@123"
        )
        member_group=Group.objects.get(name="Member")
        user.groups.add(member_group)
        
        response=self.client.post(
            reverse("login"),
            {
                "username":email,
                "password":"password@123",
            }
        )
        self.assertEqual(response.status_code,302)
        
    def test_user_cannotlogin_withwrongpassword(self):
        username=fake.user_name()
        email=fake.email()
        
        user=User.objects.create_user(
            username=username,
            email=email,
            password="password@123"
        )
        response=self.client.post(
            reverse("login"),
            {
                "username":email,
                "password":"wrongpassword",
            }
        )
        self.assertEqual(response.status_code,200)
        self.assertNotEqual(response.status_code,302)
        
    def test_member_canaccess_member_dashboard(self):
        username=fake.user_name()
        email=fake.email()
        
        user=User.objects.create_user(
            username=username,
            email=email,
            password="password@123"
        )
        member_group=Group.objects.get(name="Member")
        user.groups.add(member_group)
        
        self.client.login(username=email,password="password@123")
        response=self.client.get(reverse("member_dashboard"))
        self.assertEqual(response.status_code,200)
        
    def test_member_cannotaccess_librarian_dashboard(self):
        username=fake.user_name()
        email=fake.email()
        
        user=User.objects.create_user(
            username=username,
            email=email,
            password="password@123"
        )
        member_group=Group.objects.get(name="Member")
        user.groups.add(member_group)
        self.client.login(username=email,password="password@123")
        response=self.client.get(reverse("librarian_dashboard"))
        self.assertEqual(response.status_code,403)
        
    def test_librarian_canaccess_librarian_dashboard(self):
        username=fake.user_name()
        email=f"{username}@library.com"
        
        user=User.objects.create_user(
            username=username,
            email=email,
            password="password@123"
        )
        librarian_group=Group.objects.get(name="Librarian")
        user.groups.add(librarian_group)
        self.client.login(username=email,password="password@123")
        response=self.client.get(reverse("librarian_dashboard"))
        self.assertEqual(response.status_code,200)
        
    def test_librarian_cannotaccess_member_dashboard(self):
        username=fake.user_name()
        email=f"{username}@library.com"
        
        user=User.objects.create_user(
            username=username,
            email=email,
            password="password@123"
        )
        librarian_group=Group.objects.get(name="Librarian")
        user.groups.add(librarian_group)
        self.client.login(username=email,password="password@123")
        response=self.client.get(reverse("member_dashboard"))
        self.assertEqual(response.status_code,403)
        
    def test_groups_are_created(self):
        call_command("create_groups")
        self.assertTrue(
            Group.objects.filter(
                name="Admin"
            ).exists()
        )
        self.assertTrue(
            Group.objects.filter(
                name="Librarian"
            ).exists()
        )
        self.assertTrue(
            Group.objects.filter(
                name="Member"
            ).exists()
        )
        