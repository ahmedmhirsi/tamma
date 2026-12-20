#!/usr/bin/env python
import sys
sys.path.insert(0, r'D:\tammapp\fieldops_tn')
import os
os.chdir(r'D:\tammapp\fieldops_tn')
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings'

import django
django.setup()

from users.models import CustomUser
from rest_framework_simplejwt.tokens import RefreshToken
from django.test import Client

# Test: login via endpoint, then use token in subsequent request
user = CustomUser.objects.create_user(
    email='test@example.com',
    first_name='Test',
    last_name='User',
    password='Password123!',
)

client = Client()

# Login via endpoint
login_response = client.post(
    '/api/users/login/',
    {'email': 'test@example.com', 'password': 'Password123!'},
    content_type='application/json'
)
print(f'Login response: {login_response.status_code}')

# Extract refresh token
if login_response.status_code == 200:
    data = login_response.data
    print(f'Login data keys: {list(data.keys()) if data else None}')
    refresh_token = data.get('refresh_token', '')
    access_token = data.get('access_token', '')
    print(f'Refresh token: {refresh_token[:20] if refresh_token else "None"}')
    print(f'Access token: {access_token[:20] if access_token else "None"}')
    
    # Make request with token in Authorization header
    response = client.get(
        '/api/users/me/',
        HTTP_AUTHORIZATION=f'Bearer {access_token}'
    )
    print(f'GET /me/ status: {response.status_code}')
    print(f'GET /me/ data: {response.data}')
else:
    print(f'Login failed: {login_response.data}')