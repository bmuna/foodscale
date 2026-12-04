from django.test import TestCase

from users.models import User

from rest_framework import status
from rest_framework.test import APITestCase


class UserModelTests(TestCase):

    def test_create_user(self):
        user = User.objects.create_user(
            email="Brook@example.com",
            password="SecurePassword123!",
            first_name="Brook",
            last_name="Yonas",
        )

        self.assertEqual(user.email, "brook@example.com")
        self.assertTrue(user.check_password("SecurePassword123!"))
        self.assertNotEqual(user.password, "SecurePassword123!")

    def test_create_user_requires_email(self):
        with self.assertRaises(ValueError):
            User.objects.create_user(
                email="",
                password="SecurePassword123!",
            )

    def test_user_has_uuid_primary_key(self):
        user = User.objects.create_user(
            email="uuid@example.com",
            password="SecurePassword123!",
            first_name="Test",
            last_name="User",
        )

        self.assertIsNotNone(user.id)
        self.assertEqual(user.id.version, 4)

    def test_create_superuser(self):
        user = User.objects.create_superuser(
            email="admin@example.com",
            password="SecurePassword123!",
            first_name="Admin",
            last_name="User",
        )

        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)
        self.assertTrue(user.is_active)

    def test_create_user_requires_password(self):
        with self.assertRaises(ValueError):
            User.objects.create_user(
                email="nopassword@example.com",
                password=None,
                first_name="Test",
                last_name="User",
            )


class UserRegistrationAPITests(APITestCase):
    def setUp(self):
        self.url = "/api/v1/users/register/"
        self.payload = {
            "email": "newuser@example.com",
            "password": "SecurePass123!",
            "first_name": "New",
            "last_name": "User",
        }

    def test_user_can_register(self):
        response = self.client.post(
            self.url,
            self.payload,
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["email"], "newuser@example.com")
        self.assertNotIn("password", response.data)

        user = User.objects.get(email="newuser@example.com")
        self.assertTrue(user.check_password("SecurePass123!"))

    def test_duplicate_email_is_rejected(self):
        User.objects.create_user(
            email="newuser@example.com",
            password="ExistingPass123!",
            first_name="Existing",
            last_name="User",
        )

        response = self.client.post(
            self.url,
            self.payload,
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_registration_requires_password(self):
        payload = self.payload.copy()
        payload.pop("password")

        response = self.client.post(
            self.url,
            payload,
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


    def test_registration_rejects_short_password(self):
        payload = self.payload.copy()
        payload["password"] = "short123"

        response = self.client.post(
            self.url,
            payload,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )


    def test_registration_rejects_numeric_only_password(self):
        payload = self.payload.copy()
        payload["password"] = "123456789012"

        response = self.client.post(
            self.url,
            payload,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_registration_rejects_common_password(self):
        payload = self.payload.copy()
        payload["password"] = "password12345"

        response = self.client.post(
            self.url,
            payload,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_registration_rejects_password_similar_to_first_name(self):
        payload = self.payload.copy()
        payload["first_name"] = "Alexandria"
        payload["password"] = "Alexandria123!"

        response = self.client.post(
            self.url,
            payload,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )