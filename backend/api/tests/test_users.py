from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from api.tests.utils import auth_client, create_user

User = get_user_model()


class UserTests(APITestCase):
    def test_create_user(self):
        response = self.client.post(reverse("user-list"), {"username": "alice", "password": "pass12345", "email": "a@test.com"})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(username="alice")
        self.assertTrue(user.check_password("pass12345"))
        self.assertNotIn("password", response.data)

    def test_create_user_requires_password(self):
        response = self.client.post(reverse("user-list"), {"username": "alice"})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("password", response.data)

    def test_user_can_retrieve_self(self):
        user = create_user("alice")
        client = auth_client(user)
        response = client.get(reverse("user-detail", args=[user.id]))
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_user_cannot_retrieve_another_user(self):
        user = create_user("alice")
        other = create_user("bob")
        client = auth_client(user)
        response = client.get(reverse("user-detail", args=[other.id]))
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_user_can_update_self(self):
        user = create_user("alice")
        client = auth_client(user)
        response = client.patch(reverse("user-detail", args=[user.id]), {"first_name": "Alice"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        user.refresh_from_db()
        self.assertEqual(user.first_name, "Alice")

    def test_user_cannot_update_another_user(self):
        user = create_user("alice")
        other = create_user("bob")
        client = auth_client(user)
        response = client.patch(reverse("user-detail", args=[other.id]), {"first_name": "Hack"})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_non_admin_cannot_list_users(self):
        user = create_user("alice")
        client = auth_client(user)
        response = client.get(reverse("user-list"))
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_can_list_users(self):
        admin = create_user("admin")
        admin.is_staff = True
        admin.save()
        client = auth_client(admin)
        response = client.get(reverse("user-list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_non_admin_cannot_delete_user(self):
        user = create_user("alice")
        other = create_user("bob")
        client = auth_client(user)
        response = client.delete(reverse("user-detail", args=[other.id]))
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)