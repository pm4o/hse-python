from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from api.tests.utils import auth_client, create_post, create_post_like, create_user


class PostLikeTests(APITestCase):
    def test_list_requires_auth(self):
        response = self.client.get(reverse("postlike-list"))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_list_returns_only_current_user_likes(self):
        user = create_user("alice")
        other = create_user("bob")
        post = create_post(other)
        own_like = create_post_like(user, post)
        create_post_like(other, post)
        client = auth_client(user)
        response = client.get(reverse("postlike-list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["id"], own_like.id)

    def test_create_post_like_sets_user_from_request(self):
        user = create_user("alice")
        post = create_post(create_user("bob"))
        client = auth_client(user)
        response = client.post(reverse("postlike-list"), {"post": post.id, "user": 999})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["user"], user.id)

    def test_duplicate_post_like_returns_400(self):
        user = create_user("alice")
        post = create_post(create_user("bob"))
        create_post_like(user, post)
        client = auth_client(user)
        response = client.post(reverse("postlike-list"), {"post": post.id})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_patch_is_not_allowed(self):
        user = create_user("alice")
        like = create_post_like(user, create_post(user))
        client = auth_client(user)
        response = client.patch(reverse("postlike-detail", args=[like.id]), {"post": like.post_id})
        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

    def test_owner_can_delete_like(self):
        user = create_user("alice")
        like = create_post_like(user, create_post(user))
        client = auth_client(user)
        response = client.delete(reverse("postlike-detail", args=[like.id]))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)