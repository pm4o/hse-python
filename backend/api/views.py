from django.contrib.auth import get_user_model
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Comment, CommentLike, Post, PostLike
from .serializers import CommentSerializer, PostSerializer, UserSerializer

User = get_user_model()


def seed_user_id():
    u, _ = User.objects.get_or_create(username="seed")
    return u.id


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all().order_by("id")
    serializer_class = UserSerializer


class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.all().order_by("-created_at")
    serializer_class = PostSerializer

    def perform_create(self, serializer):
        serializer.save(author_id=seed_user_id())

    @action(methods=["post"], detail=True)
    def like(self, request, pk=None):
        PostLike.objects.get_or_create(user_id=seed_user_id(), post=self.get_object())
        return Response(status=status.HTTP_204_NO_CONTENT)


class CommentViewSet(viewsets.ModelViewSet):
    queryset = Comment.objects.all().order_by("-created_at")
    serializer_class = CommentSerializer

    def perform_create(self, serializer):
        serializer.save(author_id=seed_user_id())

    @action(methods=["post"], detail=True)
    def like(self, request, pk=None):
        CommentLike.objects.get_or_create(user_id=seed_user_id(), comment=self.get_object())
        return Response(status=status.HTTP_204_NO_CONTENT)