from django.contrib import admin
from .models import Post, Comment, Subscriber

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ("title", "author")   
    list_filter = ("author",)            
    search_fields = ("title", "content")
    ordering = ("-id",)  

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("post", "user")      
    list_filter = ("user",)
    search_fields = ("text",)

@admin.register(Subscriber)
class SubscriberAdmin(admin.ModelAdmin):
    list_display = ("email",)            
    search_fields = ("email",)
    ordering = ("email",)