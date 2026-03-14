from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from api.models import Comment, CommentLike, Post, PostLike

User = get_user_model()


def create_user(username, password="pass12345"):
    return User.objects.create_user(username=username, password=password)


def auth_client(user):
    client = APIClient()
    client.force_authenticate(user=user)
    return client


def create_post(author, title="Title", body="Body"):
    return Post.objects.create(author=author, title=title, body=body)


def create_comment(author, post, body="Comment body"):
    return Comment.objects.create(author=author, post=post, body=body)


def create_post_like(user, post):
    return PostLike.objects.create(user=user, post=post)


def create_comment_like(user, comment):
    return CommentLike.objects.create(user=user, comment=comment)