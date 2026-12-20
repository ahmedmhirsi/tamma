#!/usr/bin/env python
import sys
sys.path.insert(0, r'D:\tammapp\fieldops_tn')
import os
os.chdir(r'D:\tammapp\fieldops_tn')
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings'

import django
django.setup()

from users.models import CustomUser
from users.serializers import PasswordChangeSerializer
from rest_framework import status
from django.test import Client

# Setup
user = CustomUser.objects.create_user(
    email='testchange@example.com',
    first_name='Test',
    last_name='User',
    password='Password123!',
)

client = Client()
# Login
response = client.post(
    '/api/users/login/',
    {'email': 'testchange@example.com', 'password': 'Password123!'},
    content_type='application/json'
)
print(f'Login status: {response.status_code}')

# Try password change with correct old password
response = client.put(
    '/api/users/password/change/',
    {'old_password': 'Password123!', 'new_password': 'NewPassword456!', 'new_password_confirm': 'NewPassword456!'},
    content_type='application/json'
)
print(f'Change pw status: {response.status_code}')
print(f'Change pw data: {response.data}')