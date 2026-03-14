from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from api.models import CommentLike
from api.tests.utils import auth_client, create_comment, create_comment_like, create_post, create_user


class CommentTests(APITestCase):
    def test_list_comments_is_public(self):
        user = create_user("alice")
        post = create_post(user)
        create_comment(user, post)
        response = self.client.get(reverse("comment-list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_retrieve_comment_is_public(self):
        user = create_user("alice")
        comment = create_comment(user, create_post(user))
        response = self.client.get(reverse("comment-detail", args=[comment.id]))
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_create_comment_requires_auth(self):
        post = create_post(create_user("alice"))
        response = self.client.post(reverse("comment-list"), {"post": post.id, "body": "B"})
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_comment_sets_author_from_request_user(self):
        user = create_user("alice")
        post = create_post(create_user("bob"))
        client = auth_client(user)
        response = client.post(reverse("comment-list"), {"post": post.id, "body": "B", "author": 999})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["author"], user.id)

    def test_author_can_update_comment(self):
        user = create_user("alice")
        comment = create_comment(user, create_post(user))
        client = auth_client(user)
        response = client.patch(reverse("comment-detail", args=[comment.id]), {"body": "New"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_non_author_cannot_update_comment(self):
        owner = create_user("alice")
        comment = create_comment(owner, create_post(owner))
        client = auth_client(create_user("bob"))
        response = client.patch(reverse("comment-detail", args=[comment.id]), {"body": "Hack"})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_author_can_delete_comment(self):
        user = create_user("alice")
        comment = create_comment(user, create_post(user))
        client = auth_client(user)
        response = client.delete(reverse("comment-detail", args=[comment.id]))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_like_comment_requires_auth(self):
        owner = create_user("alice")
        comment = create_comment(owner, create_post(owner))
        response = self.client.post(reverse("comment-like", args=[comment.id]))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_like_comment_is_idempotent(self):
        user = create_user("alice")
        owner = create_user("bob")
        comment = create_comment(owner, create_post(owner))
        client = auth_client(user)
        url = reverse("comment-like", args=[comment.id])
        self.assertEqual(client.post(url).status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(client.post(url).status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(CommentLike.objects.filter(user=user, comment=comment).count(), 1)

    def test_comment_stats_returns_correct_counts(self):
        owner = create_user("alice")
        liker = create_user("bob")
        comment = create_comment(owner, create_post(owner))
        create_comment_like(liker, comment)
        response = self.client.get(reverse("comment-stats", args=[comment.id]))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["likes_count"], 1)