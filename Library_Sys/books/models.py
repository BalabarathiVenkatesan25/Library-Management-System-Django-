from django.db import models

class Book(models.Model):
    
    genre_list=[
        ("Education","Education"),
        ("Non-Fiction","Non-Fiction"),
        ("Fiction","Fiction"),
        ("Fantasy","Fantasy"),
        ("Sci-Fi","Sci-Fi"),
        ("Rom-Com","Rom-Com"),
        ("Horror & Thriller","Horror & Thriller"),
        ("History & Biography","History & Biography"),
        ("Poetry & Drama","Poetry & Drama"),
        ("Action & Adventure","Action & Adventure"),
        ("Mystery & Detective","Mystery & Detective"),
        ("Biography","Biography"),
        ("Others","Others"),
    ]
    
    title=models.CharField(max_length=100)
    author=models.CharField(max_length=100)
    genre=models.CharField(max_length=100, choices=genre_list)
    description=models.TextField(max_length=1000)
    isbn=models.CharField(max_length=13,unique=True)
    cover_picture=models.ImageField(upload_to='covers/',null=True,blank=True)
    total_copies=models.IntegerField(default=1)
    available_copies=models.IntegerField(default=1)
    
    class Meta:
        ordering=['title']
        
    def __str__(self):
        return self.title