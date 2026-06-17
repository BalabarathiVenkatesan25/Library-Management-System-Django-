from .forms import BookForm
from .models import Book
from django.urls import reverse_lazy
from django.views.generic import CreateView, UpdateView, DeleteView, ListView, DetailView
from accounts.mixins import LibrarianRequiredMixin
from ajax_datatable.views import AjaxDatatableView
from django.urls import reverse

class BookCreateView(LibrarianRequiredMixin, CreateView):
    model=Book
    form_class=BookForm
    template_name='books/book_create.html'
    success_url=reverse_lazy('books:books_list')
    
class BookDeleteView(LibrarianRequiredMixin, DeleteView):
    model=Book
    template_name='books/book_delete.html'
    success_url=reverse_lazy('books:books_list')
    
class BookUpdateView(LibrarianRequiredMixin, UpdateView):
    model=Book
    form_class=BookForm
    template_name='books/book_update.html'
    success_url=reverse_lazy('books:books_list')

class BookListView(ListView):
    model=Book
    template_name='books/books_list.html'
    context_object_name='books'
    
    def get_context_data(self, **kwargs):
        context=super().get_context_data(**kwargs)
        user=self.request.user
        context["can_manage_books"]=(
            user.is_superuser
            or user.groups.filter(name="Admin").exists()
            or user.groups.filter(name="Librarian").exists()
        )
        return context
    
class BookDetailView(DetailView):
    model=Book
    template_name='books/book_detail.html'
    context_object_name='book'
    
class BookAjaxDatatableView(AjaxDatatableView):
    model=Book
    title="Books"
    initial_order=[["title","asc"]]
    
    column_defs=[
        {"name":"title","visible":True,"searchable":True},
        {"name":"author","visible":True,"searchable":True},
        {"name":"genre","visible":True,"searchable":True},
        {"name":"isbn","visible":True,"searchable":True},
        {"name":"description","visible":True,"searchable":True},
        {"name":"status","title":"Availability","searchable":True,"orderable":False},
        {"name":"actions","title":"Actions","searchable":False,"orderable":False},
    ]
    
    def customize_row(self,row,obj):
        if obj.available_copies>0:
            row["status"]='<span class="badge bg-success">Available</span>'
        else:
            row["status"]='<span class="badge bg-danger">Not Available</span>'
        
        user=self.request.user
        
        is_member=user.groups.filter(name="Member").exists()
        
        actions=f'''
        <button type="button" class="btn btn-primary btn-sm view-btn" data-url="{reverse("books:book_detail",args=[obj.pk])}">
            View
        </button>
        '''
        if is_member:
            if obj.available_copies>0:
                actions+=f'''
                <button type="button" class="btn btn-warning btn-sm reserve-btn"
                data-url="{reverse("reservations:create_reservation",args=[obj.pk])}">
                    Reserve
                </button>
                '''
            else:
                actions+='''<button class="btn btn-secondary btn-sm" disabled>Out of Stock</button>'''
            
        can_manage_books=(
            user.is_superuser
            or user.groups.filter(name="Admin").exists()
            or user.groups.filter(name="Librarian").exists()
        )
        if can_manage_books:
            actions+=f'''
            <button type="button" class="btn btn-warning btn-sm update-btn" data-url="{reverse("books:book_update",args=[obj.pk])}">
                Update
            </button>
            <button type="button" class="btn btn-danger btn-sm delete-btn" data-url="{reverse("books:book_delete",args=[obj.pk])}">
                Delete
            </button>
            '''
        row["actions"]=actions
        