from django.contrib.auth.models import Group
from django.contrib.auth.views import LoginView
from django.urls import reverse_lazy
from django.views.generic import CreateView
from .forms import RegisterForm,LoginForm
from .models import User
from django.views.generic import TemplateView
from .mixins import AdminRequiredMixin, LibrarianRequiredMixin, MemberRequiredMixin 

class RegisterView(CreateView):
    model=User
    form_class=RegisterForm
    template_name='accounts/register.html'
    success_url=reverse_lazy('login')
    def form_valid(self,form):
        response=super().form_valid(form)
        selected_role=form.cleaned_data['role']
        group=Group.objects.get(name=selected_role)
        self.object.groups.add(group)
        return response

class CustomLoginView(LoginView):
    template_name='accounts/login.html'
    authentication_form=LoginForm
    
    def get_success_url(self):
        user=self.request.user
        
        if user.is_superuser or user.groups.filter(name="Admin").exists():
            return reverse_lazy('admin_dashboard')
        if user.groups.filter(name="Librarian").exists():
            return reverse_lazy('librarian_dashboard')
        if user.groups.filter(name="Member").exists():
            return reverse_lazy('member_dashboard')
        return reverse_lazy('login')
    
class AdminDashboardView(AdminRequiredMixin,TemplateView):
    template_name='accounts/admin_dashboard.html'
    
class LibrarianDashboardView(LibrarianRequiredMixin,TemplateView):
    template_name='accounts/librarian_dashboard.html'
    
class MemberDashboardView(MemberRequiredMixin,TemplateView):
    template_name='accounts/member_dashboard.html'


