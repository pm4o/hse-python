from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from api.tests.utils import create_user


class AuthTests(APITestCase):
    def test_token_obtain_pair_success(self):
        create_user("alice")
        response = self.client.post(reverse("token_obtain_pair"), {"username": "alice", "password": "pass12345"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    def test_token_obtain_pair_invalid_password(self):
        create_user("alice")
        response = self.client.post(reverse("token_obtain_pair"), {"username": "alice", "password": "wrong"})
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_token_refresh_success(self):
        create_user("alice")
        tokens = self.client.post(reverse("token_obtain_pair"), {"username": "alice", "password": "pass12345"}).data
        response = self.client.post(reverse("token_refresh"), {"refresh": tokens["refresh"]})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)