from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    CommentLikeViewSet,
    CommentViewSet,
    PostLikeViewSet,
    PostViewSet,
    UserViewSet,
)

router = DefaultRouter()
router.register("users", UserViewSet)
router.register("posts", PostViewSet)
router.register("comments", CommentViewSet)
router.register("post-likes", PostLikeViewSet)
router.register("comment-likes", CommentLikeViewSet)

urlpatterns = [path("", include(router.urls))]