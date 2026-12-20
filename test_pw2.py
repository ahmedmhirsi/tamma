#!/usr/bin/env python
import sys
sys.path.insert(0, r'D:\tammapp\fieldops_tn')
import os
os.chdir(r'D:\tammapp\fieldops_tn')
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings'

import django
django.setup()

from users.models import CustomUser
from django.contrib.auth import login
from django.test import Client

# Setup
user = CustomUser.objects.create_user(
    email='testchange@example.com',
    first_name='Test',
    last_name='User',
    password='Password123!',
)

# Use Django's test Client with login method
client = Client()
# Login using Django's built-in login
login_success = client.login(
    username=user.email,
    password='Password123!'
)
print(f'Django login success: {login_success}')

# Try password change with correct old password
response = client.put(
    '/api/users/password/change/',
    {'old_password': 'Password123!', 'new_password': 'NewPassword456!', 'new_password_confirm': 'NewPassword456!'},
    content_type='application/json'
)
print(f'Change pw status: {response.status_code}')
print(f'Change pw data: {response.data}')