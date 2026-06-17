from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User
from django import forms
from django.core.exceptions import ValidationError
from django.conf import settings

class RegisterForm(UserCreationForm):
    Role=[
        ("","Select Role"),
        ("Librarian","Librarian"),
        ("Member","Student"),
    ]
    
    username=forms.CharField(
        widget=forms.TextInput(attrs={"autofocus":True,"class":"form-control","placeholder":"Enter your name"}),
    )
    
    email=forms.EmailField(
        widget=forms.EmailInput(attrs={"class":"form-control","placeholder":"Enter your Mail ID"}),
    )
    
    password1=forms.CharField(label="Password",
        widget=forms.PasswordInput(attrs={"class":"form-control","placeholder":"Enter Password"}),
    )
    
    password2=forms.CharField(label="Confirm Password",
        widget=forms.PasswordInput(attrs={"class":"form-control","placeholder":"Confirm Password"}),
    )
    
    role=forms.ChoiceField(choices=Role,label="Register as",
        widget=forms.Select(attrs={"class":"form-control select2"}))
    
    class Meta:
        model=User
        fields=["username","email","password1","password2","role"]
    
    def clean(self):
        cleaned_data=super().clean()
        role=cleaned_data.get("role")
        email=cleaned_data.get("email")
        if (role=="Librarian" and not email.endswith(settings.OFFICIAL_LIBRARY_DOMAIN)):
            raise  ValidationError("Only official library emails can register as Librarian")
        
class LoginForm(AuthenticationForm):
    username=forms.EmailField(
        label="Email",
        widget=forms.EmailInput(attrs={"autofocus":True,"class":"form-control","placeholder":"Enter your Registered Mail ID"}),
    )
    password=forms.CharField(
        widget=forms.PasswordInput(attrs={"class":"form-control","placeholder":"Enter valid Password"}),
    )