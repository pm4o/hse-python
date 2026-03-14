from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from api.tests.utils import auth_client, create_comment, create_comment_like, create_post, create_user


class CommentLikeTests(APITestCase):
    def test_list_requires_auth(self):
        response = self.client.get(reverse("commentlike-list"))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_list_returns_only_current_user_likes(self):
        user = create_user("alice")
        other = create_user("bob")
        comment = create_comment(other, create_post(other))
        own_like = create_comment_like(user, comment)
        create_comment_like(other, comment)
        client = auth_client(user)
        response = client.get(reverse("commentlike-list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["id"], own_like.id)

    def test_create_comment_like_sets_user_from_request(self):
        user = create_user("alice")
        owner = create_user("bob")
        comment = create_comment(owner, create_post(owner))
        client = auth_client(user)
        response = client.post(reverse("commentlike-list"), {"comment": comment.id, "user": 999})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["user"], user.id)

    def test_duplicate_comment_like_returns_400(self):
        user = create_user("alice")
        owner = create_user("bob")
        comment = create_comment(owner, create_post(owner))
        create_comment_like(user, comment)
        client = auth_client(user)
        response = client.post(reverse("commentlike-list"), {"comment": comment.id})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_patch_is_not_allowed(self):
        user = create_user("alice")
        comment = create_comment(user, create_post(user))
        like = create_comment_like(user, comment)
        client = auth_client(user)
        response = client.patch(reverse("commentlike-detail", args=[like.id]), {"comment": like.comment_id})
        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)

    def test_owner_can_delete_like(self):
        user = create_user("alice")
        comment = create_comment(user, create_post(user))
        like = create_comment_like(user, comment)
        client = auth_client(user)
        response = client.delete(reverse("commentlike-detail", args=[like.id]))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)