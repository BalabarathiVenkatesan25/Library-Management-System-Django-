from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission

class Command(BaseCommand):
    help="Create default groups and assign permissions"
    def handle(self,*args,**kwargs):
        admin_group,created=Group.objects.get_or_create(name="Admin")
        librarian_group,created=Group.objects.get_or_create(name="Librarian")
        member_group,created=Group.objects.get_or_create(name="Member")
        
        all_permissions=Permission.objects.all()
        admin_group.permissions.set(all_permissions)
        
        librarian_permissions=Permission.objects.filter(
            content_type__app_label__in=[
                "books",
                "reservations",
                "borrowings",
            ]
        )
        librarian_group.permissions.set(librarian_permissions)
        
        member_permissions=Permission.objects.filter(
            codename__in=[
                "view_book",
                "view_reservation",
                "add_reservation",
                "change_reservation",
                "view_borrowing",
            ]
        )
        member_group.permissions.set(member_permissions)
        
        admin_group.save()
        librarian_group.save()
        member_group.save()
        
        self.stdout.write(self.style.SUCCESS("Groups created successfully"))