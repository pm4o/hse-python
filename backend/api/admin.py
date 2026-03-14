from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Post, Comment, PostLike, CommentLike

admin.site.register(User, UserAdmin)
admin.site.register(Post)
admin.site.register(Comment)
admin.site.register(PostLike)
admin.site.register(CommentLike)
