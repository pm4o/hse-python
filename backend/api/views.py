from django.contrib.auth import get_user_model
from django.db.models import Count
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated
from rest_framework.response import Response

from .models import Comment, CommentLike, Post, PostLike
from .permissions import IsAuthorOrReadOnly, IsOwner, IsSelfOrAdmin
from .serializers import (
    CommentLikeSerializer,
    CommentSerializer,
    PostLikeSerializer,
    PostSerializer,
    UserSerializer,
)

User = get_user_model()


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all().order_by("id")
    serializer_class = UserSerializer

    def get_permissions(self):
        if self.action == "create":
            permission_classes = [AllowAny]
        elif self.action == "list" or self.action == "destroy":
            permission_classes = [IsAdminUser]
        else:
            permission_classes = [IsAuthenticated, IsSelfOrAdmin]
        return [permission() for permission in permission_classes]


class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.all().order_by("-created_at")
    serializer_class = PostSerializer

    def get_permissions(self):
        if self.action in ["list", "retrieve", "stats", "light"]:
            permission_classes = [AllowAny]
        elif self.action in ["create", "like"]:
            permission_classes = [IsAuthenticated]
        else:
            permission_classes = [IsAuthenticated, IsAuthorOrReadOnly]
        return [permission() for permission in permission_classes]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    @action(methods=["post"], detail=True)
    def like(self, request, pk=None):
        PostLike.objects.get_or_create(user=request.user, post=self.get_object())
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(methods=["get"], detail=True)
    def stats(self, request, pk=None):
        post = (
            Post.objects.filter(pk=self.get_object().pk)
            .annotate(likes_count=Count("likes", distinct=True), comments_count=Count("comments", distinct=True))
            .values("id", "likes_count", "comments_count")
            .get()
        )
        return Response(post)

    @action(methods=["get"], detail=False)
    def light(self, request):
        qs = (
            Post.objects.all()
            .order_by("-created_at")
            .annotate(likes_count=Count("likes", distinct=True), comments_count=Count("comments", distinct=True))
            .values("id", "author_id", "title", "created_at", "likes_count", "comments_count")
        )
        return Response(list(qs))


class CommentViewSet(viewsets.ModelViewSet):
    queryset = Comment.objects.all().order_by("-created_at")
    serializer_class = CommentSerializer

    def get_permissions(self):
        if self.action in ["list", "retrieve", "stats"]:
            permission_classes = [AllowAny]
        elif self.action in ["create", "like"]:
            permission_classes = [IsAuthenticated]
        else:
            permission_classes = [IsAuthenticated, IsAuthorOrReadOnly]
        return [permission() for permission in permission_classes]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    @action(methods=["post"], detail=True)
    def like(self, request, pk=None):
        CommentLike.objects.get_or_create(user=request.user, comment=self.get_object())
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(methods=["get"], detail=True)
    def stats(self, request, pk=None):
        comment = (
            Comment.objects.filter(pk=self.get_object().pk)
            .annotate(likes_count=Count("likes", distinct=True))
            .values("id", "post_id", "likes_count")
            .get()
        )
        return Response(comment)


class PostLikeViewSet(viewsets.ModelViewSet):
    queryset = PostLike.objects.all().select_related("post", "user").order_by("-id")
    serializer_class = PostLikeSerializer
    http_method_names = ["get", "post", "delete", "head", "options"]

    def get_queryset(self):
        if not self.request.user.is_authenticated:
            return PostLike.objects.none()
        return self.queryset.filter(user=self.request.user)

    def get_permissions(self):
        permission_classes = [IsAuthenticated]
        if self.action == "destroy":
            permission_classes.append(IsOwner)
        return [permission() for permission in permission_classes]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class CommentLikeViewSet(viewsets.ModelViewSet):
    queryset = CommentLike.objects.all().select_related("comment", "user").order_by("-id")
    serializer_class = CommentLikeSerializer
    http_method_names = ["get", "post", "delete", "head", "options"]

    def get_queryset(self):
        if not self.request.user.is_authenticated:
            return CommentLike.objects.none()
        return self.queryset.filter(user=self.request.user)

    def get_permissions(self):
        permission_classes = [IsAuthenticated]
        if self.action == "destroy":
            permission_classes.append(IsOwner)
        return [permission() for permission in permission_classes]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)