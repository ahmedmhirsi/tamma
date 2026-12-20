import pytest
from django.test import Client
from users.models import CustomUser


@pytest.fixture
def user_db():
    """Create a test user in the database."""
    user = CustomUser.objects.create_user(
        email='test@example.com',
        first_name='Test',
        last_name='User',
        password='TestPass123!',
    )
    yield user
    user.delete()


@pytest.fixture
def authenticated_client(user_db):
    """Create a client logged in with JWT tokens."""
    from rest_framework_simplejwt.tokens import RefreshToken
    client = Client()
    response = client.post(
        '/api/users/login/',
        {
            'email': user_db.email,
            'password': 'TestPass123!',
        },
        content_type='application/json',
    )
    tokens = response.json()
    yield client, tokens
    # Cleanup - logout
    client.post(
        '/api/users/logout/',
        {'refresh_token': tokens['refresh_token']},
        content_type='application/json',
    )


@pytest.fixture
def admin_user_db():
    """Create an admin test user in the database."""
    user = CustomUser.objects.create_superuser(
        email='admin@example.com',
        password='Admin123!',
        first_name='Admin',
    )
    yield user
    user.delete()