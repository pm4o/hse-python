from django.contrib.auth import get_user_model
from django.db.models import Count
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Comment, CommentLike, Post, PostLike
from .serializers import (
    CommentLikeSerializer,
    CommentSerializer,
    PostLikeSerializer,
    PostSerializer,
    UserSerializer,
)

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

    # агрегированные данные по посту
    @action(methods=["get"], detail=True)
    def stats(self, request, pk=None):
        post = (
            Post.objects.filter(pk=self.get_object().pk)
            .annotate(likes_count=Count("likes"), comments_count=Count("comments"))
            .values("id", "likes_count", "comments_count")
            .get()
        )
        return Response(post)

    # легковесный список постов (для быстрых списков/ленты)
    @action(methods=["get"], detail=False)
    def light(self, request):
        qs = (
            Post.objects.all()
            .order_by("-created_at")
            .annotate(likes_count=Count("likes"), comments_count=Count("comments"))
            .values("id", "author_id", "title", "created_at", "likes_count", "comments_count")
        )
        return Response(list(qs))


class CommentViewSet(viewsets.ModelViewSet):
    queryset = Comment.objects.all().order_by("-created_at")
    serializer_class = CommentSerializer

    def perform_create(self, serializer):
        serializer.save(author_id=seed_user_id())

    @action(methods=["post"], detail=True)
    def like(self, request, pk=None):
        CommentLike.objects.get_or_create(user_id=seed_user_id(), comment=self.get_object())
        return Response(status=status.HTTP_204_NO_CONTENT)

    # агрегированные данные по комменту
    @action(methods=["get"], detail=True)
    def stats(self, request, pk=None):
        comment = (
            Comment.objects.filter(pk=self.get_object().pk)
            .annotate(likes_count=Count("likes"))
            .values("id", "post_id", "likes_count")
            .get()
        )
        return Response(comment)


class PostLikeViewSet(viewsets.ModelViewSet):
    queryset = PostLike.objects.all().select_related("post", "user").order_by("-id")
    serializer_class = PostLikeSerializer

    def perform_create(self, serializer):
        serializer.save(user_id=seed_user_id())


class CommentLikeViewSet(viewsets.ModelViewSet):
    queryset = CommentLike.objects.all().select_related("comment", "user").order_by("-id")
    serializer_class = CommentLikeSerializer

    def perform_create(self, serializer):
        serializer.save(user_id=seed_user_id())