from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from api.models import PostLike
from api.tests.utils import auth_client, create_comment, create_post, create_post_like, create_user


class PostTests(APITestCase):
    def test_list_posts_is_public(self):
        user = create_user("alice")
        create_post(user)
        response = self.client.get(reverse("post-list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_retrieve_post_is_public(self):
        post = create_post(create_user("alice"))
        response = self.client.get(reverse("post-detail", args=[post.id]))
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_create_post_requires_auth(self):
        response = self.client.post(reverse("post-list"), {"title": "T", "body": "B"})
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_post_sets_author_from_request_user(self):
        user = create_user("alice")
        client = auth_client(user)
        response = client.post(reverse("post-list"), {"title": "T", "body": "B", "author": 999})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["author"], user.id)

    def test_author_can_update_post(self):
        user = create_user("alice")
        post = create_post(user)
        client = auth_client(user)
        response = client.patch(reverse("post-detail", args=[post.id]), {"title": "New"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_non_author_cannot_update_post(self):
        post = create_post(create_user("alice"))
        client = auth_client(create_user("bob"))
        response = client.patch(reverse("post-detail", args=[post.id]), {"title": "Hack"})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_author_can_delete_post(self):
        user = create_user("alice")
        post = create_post(user)
        client = auth_client(user)
        response = client.delete(reverse("post-detail", args=[post.id]))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_like_post_requires_auth(self):
        post = create_post(create_user("alice"))
        response = self.client.post(reverse("post-like", args=[post.id]))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_like_post_is_idempotent(self):
        user = create_user("alice")
        post = create_post(create_user("bob"))
        client = auth_client(user)
        url = reverse("post-like", args=[post.id])
        self.assertEqual(client.post(url).status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(client.post(url).status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(PostLike.objects.filter(user=user, post=post).count(), 1)

    def test_post_stats_returns_correct_counts(self):
        author = create_user("alice")
        liker = create_user("bob")
        post = create_post(author)
        create_comment(author, post)
        create_post_like(liker, post)
        response = self.client.get(reverse("post-stats", args=[post.id]))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["likes_count"], 1)
        self.assertEqual(response.data["comments_count"], 1)

    def test_post_light_returns_aggregated_list(self):
        author = create_user("alice")
        liker = create_user("bob")
        post = create_post(author)
        create_comment(author, post)
        create_post_like(liker, post)
        response = self.client.get(reverse("post-light"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data[0]["likes_count"], 1)
        self.assertEqual(response.data[0]["comments_count"], 1)