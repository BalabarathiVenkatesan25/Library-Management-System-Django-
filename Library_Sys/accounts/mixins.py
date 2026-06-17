from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin

class AdminRequiredMixin(LoginRequiredMixin,UserPassesTestMixin):
    def test_func(self):
        return (self.request.user.is_superuser
                or self.request.user.groups.filter(name="Admin").exists())
    
class LibrarianRequiredMixin(LoginRequiredMixin,UserPassesTestMixin):
    def test_func(self):
        return ( self.request.user.groups.filter(name="Librarian").exists() or self.request.user.groups.filter(name="Admin").exists() )
    
class MemberRequiredMixin(LoginRequiredMixin,UserPassesTestMixin):
    def test_func(self):
        return self.request.user.groups.filter(name="Member").exists()

