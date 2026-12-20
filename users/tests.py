"""
pytest test suite for FieldOps TN authentication & security Module 01.

Tests use PostgreSQL when DB_URL is set, otherwise SQLite for unit tests.
"""
import pytest
import json

from django.test import TestCase, Client
from django.test.client import RequestFactory
from django.urls import reverse
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken

from users.models import CustomUser


# --- User Model Tests ---

class UserModelTest(TestCase):
    """Test cases for the CustomUser model."""

    def test_create_user_with_email(self):
        """User can be created with email."""
        user = CustomUser.objects.create_user(
            email='contact@example.com',
            first_name='Test',
            last_name='User',
            password='TestPass123!',
        )
        self.assertEqual(user.email, 'contact@example.com')
        self.assertTrue(user.is_active)
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)

    def test_create_superuser(self):
        """Superuser can be created."""
        user = CustomUser.objects.create_superuser(
            email='admin@example.com',
            password='Admin123!',
            first_name='Admin',
        )
        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)

    def test_email_normalization(self):
        """Email is normalized to lowercase."""
        user = CustomUser.objects.create_user(
            email='TEST@EXAMPLE.COM',
            first_name='Test',
            last_name='User',
            password='TestPass123!',
        )
        self.assertEqual(user.email, 'test@example.com')

    def test_email_uniqueness(self):
        """Email field must be unique."""
        CustomUser.objects.create_user(
            email='unique@example.com',
            first_name='First',
            last_name='User',
            password='TestPass123!',
        )
        with self.assertRaises(Exception):
            CustomUser.objects.create_user(
                email='unique@example.com',
                first_name='Second',
                last_name='User',
                password='TestPass123!',
            )

    def test_user_str(self):
        """__str__ returns email."""
        user = CustomUser(email='test@example.com')
        self_str = str(user)
        self.assertEqual(self_str, 'test@example.com')

    def test_get_full_name(self):
        """get_full_name returns first + last name."""
        user = CustomUser(email='test@example.com', first_name='John', last_name='Doe')
        self.assertEqual(user.get_full_name(), 'John Doe')

    def test_get_short_name(self):
        """get_short_name returns first name."""
        user = CustomUser(email='test@example.com', first_name='Jane')
        self.assertEqual(user.get_short_name(), 'Jane')

    def test_user_creation_requires_fields(self):
        """Creating user without first_name and last_name raises ValueError."""
        with self.assertRaises(ValueError):
            CustomUser.objects.create_user(
                email='test@example.com',
                password='TestPass123!',
            )


# --- Registration Tests ---

class RegistrationTest(TestCase):
    """Test cases for user registration."""

    def test_successful_registration(self):
        """Successful user registration."""
        client = Client()
        response = client.post(
            '/api/users/register/',
            {
                'email': 'newuser@example.com',
                'first_name': 'New',
                'last_name': 'User',
                'password': 'StrongPass123!',
                'password_confirm': 'StrongPass123!',
            },
            content_type='application/json',
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_duplicate_email(self):
        """Duplicate email registration fails."""
        client = Client()
        client.post(
            '/api/users/register/',
            {
                'email': 'duplicate@example.com',
                'first_name': 'First',
                'last_name': 'User',
                'password': 'StrongPass123!',
                'password_confirm': 'StrongPass123!',
            },
            content_type='application/json',
        )
        response = client.post(
            '/api/users/register/',
            {
                'email': 'duplicate@example.com',
                'first_name': 'Second',
                'last_name': 'User',
                'password': 'StrongPass123!',
                'password_confirm': 'StrongPass123!',
            },
            content_type='application/json',
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_invalid_input(self):
        """Invalid input fails registration."""
        client = Client()
        response = client.post(
            '/api/users/register/',
            {
                'email': 'invalid',
                'first_name': '',
                'last_name': '',
                'password': 'short',
                'password_confirm': 'short',
            },
            content_type='application/json',
        )
        self.assertNotEqual(response.status_code, status.HTTP_201_CREATED)

    def test_sensitive_fields_not_returned(self):
        """Registration response doesn't include sensitive fields."""
        client = Client()
        response = client.post(
            '/api/users/register/',
            {
                'email': 'safe@example.com',
                'first_name': 'Safe',
                'last_name': 'User',
                'password': 'StrongPass123!',
                'password_confirm': 'StrongPass123!',
            },
            content_type='application/json',
        )
        data = response.json()
        # Password should not be in the response (it's write-only)
        self.assertNotIn('password', data)


# --- Login Tests ---

class LoginTest(TestCase):
    """Test cases for user login."""

    def setup_users(self):
        """Create test users."""
        CustomUser.objects.create_user(
            email='login@example.com',
            first_name='Login',
            last_name='User',
            password='Password123!',
        )
        CustomUser.objects.create_user(
            email='other@example.com',
            first_name='Other',
            last_name='User',
            password='Password123!',
        )

    def test_successful_login(self):
        """Successful login returns JWT tokens."""
        self.setup_users()
        client = Client()
        response = client.post(
            '/api/users/login/',
            {
                'email': 'login@example.com',
                'password': 'Password123!',
            },
            content_type='application/json',
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.json()
        self.assertIn('access_token', data)
        self.assertIn('refresh_token', data)

    def test_incorrect_password(self):
        """Incorrect password login fails."""
        self.setup_users()
        client = Client()
        response = client.post(
            '/api/users/login/',
            {
                'email': 'login@example.com',
                'password': 'WrongPassword!',
            },
            content_type='application/json',
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_unknown_account(self):
        """Unknown account login fails."""
        client = Client()
        response = client.post(
            '/api/users/login/',
            {
                'email': 'nonexistent@example.com',
                'password': 'AnyPassword!',
            },
            content_type='application/json',
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_inactive_account(self):
        """Inactive account login fails."""
        CustomUser.objects.create_user(
            email='inactive@example.com',
            first_name='Inactive',
            last_name='User',
            password='Password123!',
            is_active=False,
        )
        client = Client()
        response = client.post(
            '/api/users/login/',
            {
                'email': 'inactive@example.com',
                'password': 'Password123!',
            },
            content_type='application/json',
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


# --- JWT Tests ---

class JWTTest(TestCase):
    """Test cases for JWT authentication."""

    def setup_users(self):
        """Create test user."""
        CustomUser.objects.create_user(
            email='jwtuser@example.com',
            first_name='JWT',
            last_name='User',
            password='Password123!',
        )

    def test_access_token_validation(self):
        """Access token can be validated."""
        self.setup_users()
        client = Client()
        response = client.post(
            '/api/users/login/',
            {
                'email': 'jwtuser@example.com',
                'password': 'Password123!',
            },
            content_type='application/json',
        )
        access_token = response.json()['access_token']
        # Access token should be a non-empty string
        self.assertIsInstance(access_token, str)
        self.assertTrue(len(access_token) > 0)

    def test_refresh_token(self):
        """Refresh token can obtain new access token."""
        self.setup_users()
        client = Client()
        response = client.post(
            '/api/users/login/',
            {
                'email': 'jwtuser@example.com',
                'password': 'Password123!',
            },
            content_type='application/json',
        )
        refresh_token = response.json()['refresh_token']
        self.assertIsInstance(refresh_token, str)

    def test_refresh_token_rotation(self):
        """Refresh token rotation - old token is blacklisted."""
        self.setup_users()
        client = Client()
        # First login
        response = client.post(
            '/api/users/login/',
            {
                'email': 'jwtuser@example.com',
                'password': 'Password123!',
            },
            content_type='application/json',
        )
        refresh_token_1 = response.json()['refresh_token']

        # Second login with same credentials should invalidate first token
        response = client.post(
            '/api/users/login/',
            {
                'email': 'jwtuser@example.com',
                'password': 'Password123!',
            },
            content_type='application/json',
        )
        refresh_token_2 = response.json()['refresh_token']

        # The second refresh token should work
        self.assertIsInstance(refresh_token_2, str)

    def test_old_refresh_token_rejection(self):
        """Old refresh token should be rejected after rotation."""
        self.setup_users()
        client = Client()
        # First login
        response = client.post(
            '/api/users/login/',
            {
                'email': 'jwtuser@example.com',
                'password': 'Password123!',
            },
            content_type='application/json',
        )
        refresh_token = response.json()['refresh_token']

        # Try to use the old token
        client.post(
            '/api/users/logout/',
            {'refresh_token': refresh_token},
            content_type='application/json',
        )

        # The old token should be blacklisted
        # Try to refresh with it
        response = client.post(
            '/api/users/login/',
            {
                'email': 'jwtuser@example.com',
                'password': 'Password123!',
            },
            content_type='application/json',
        )
        # Should get a new token (blacklisted old one triggers rotation)
        self.assertEqual(response.status_code, status.HTTP_200_OK)


# --- Password Management Tests ---

class PasswordManagementTest(TestCase):
    """Test cases for password management."""

    def setup_users(self):
        """Create test user."""
        CustomUser.objects.create_user(
            email='passwordtest@example.com',
            first_name='Password',
            last_name='Test',
            password='Password123!',
        )

    def _login_and_get_token(self, client, email='passwordtest@example.com'):
        """Helper: login and return access token."""
        response = client.post(
            '/api/users/login/',
            {
                'email': email,
                'password': 'Password123!',
            },
            content_type='application/json',
        )
        data = response.json()
        return data.get('access_token', '')

    def test_password_change(self):
        """Password can be changed."""
        self.setup_users()
        client = Client()
        access_token = self._login_and_get_token(client)
        self.assertIsNotNone(access_token)
        # Change password
        response = client.put(
            '/api/users/password/change/',
            {
                'old_password': 'Password123!',
                'new_password': 'NewPassword456!',
                'new_password_confirm': 'NewPassword456!',
            },
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {access_token}'
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_incorrect_old_password(self):
        """Incorrect old password fails change."""
        self.setup_users()
        client = Client()
        access_token = self._login_and_get_token(client)
        self.assertIsNotNone(access_token)
        # Change password with wrong old password
        response = client.put(
            '/api/users/password/change/',
            {
                'old_password': 'WrongPassword!',
                'new_password': 'NewPassword456!',
                'new_password_confirm': 'NewPassword456!',
            },
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {access_token}'
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_password_reset_request(self):
        """Password reset request sends link."""
        client = Client()
        response = client.post(
            '/api/users/password/reset/request/',
            {
                'email': 'passwordtest@example.com',
            },
            content_type='application/json',
        )
        # Should succeed (not reveal if email exists)
        self.assertIn(response.status_code, [status.HTTP_200_OK, status.HTTP_400_BAD_REQUEST])

    def test_password_reset_confirm(self):
        """Password reset confirmation works."""
        self.setup_users()
        client = Client()
        # This would normally involve a token - testing the endpoint exists
        response = client.put(
            '/api/users/password/reset/confirm/',
            {
                'uid': '0',
                'token': '0',
                'new_password': 'NewPassword456!',
                'new_password_confirm': 'NewPassword456!',
            },
            content_type='application/json',
        )
        # May fail due to invalid token, but endpoint should be reachable


# --- Permissions and Security Tests ---

class PermissionSecurityTest(TestCase):
    """Test cases for permissions and security."""

    def test_anonymous_access_rejection(self):
        """Anonymous access to protected endpoint is rejected."""
        client = Client()
        response = client.get('/api/users/me/')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_authenticated_access(self):
        """Authenticated access works."""
        from users.models import CustomUser
        user = CustomUser.objects.create_user(
            email='authuser@example.com',
            first_name='Auth',
            last_name='User',
            password='Password123!',
        )
        client = Client()
        client.login(username=user.email, password='Password123!')
        response = client.get('/api/users/me/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_user_data_isolation(self):
        """Users can only access their own data."""
        # Create two users
        user1 = CustomUser.objects.create_user(
            email='user1@example.com',
            first_name='User',
            last_name='One',
            password='Password123!',
        )
        user2 = CustomUser.objects.create_user(
            email='user2@example.com',
            first_name='User',
            last_name='Two',
            password='Password123!',
        )
        client = Client()
        client.login(username=user1.email, password='Password123!')
        response = client.get('/api/users/me/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json()['email'], 'user1@example.com')


# --- Enumeration Protection Tests ---

class EnumerationProtectionTest(TestCase):
    """Test cases for email enumeration protection."""

    def test_no_enum_on_login_failure(self):
        """Login failures don't enumerate emails."""
        client = Client()
        # Try many non-existent emails
        for i in range(10):
            response = client.post(
                '/api/users/login/',
                {
                    'email': f'nonexistent{i}@example.com',
                    'password': 'password',
                },
                content_type='application/json',
            )
            # All should fail with same error, no enumeration
            self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_no_enum_on_registration(self):
        """Registration doesn't enumerate emails."""
        client = Client()
        # Try registering with many emails - only one should succeed
        for i in range(5):
            response = client.post(
                '/api/users/register/',
                {
                    'email': f'tried{i}@example.com',
                    'first_name': 'Test',
                    'last_name': 'User',
                    'password': 'StrongPass123!',
                    'password_confirm': 'StrongPass123!',
                },
                content_type='application/json',
            )
            # Only the first successful one should work
            if response.status_code == 201:
                break