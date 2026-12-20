#!/usr/bin/env python
import sys
sys.path.insert(0, r'D:\tammapp\fieldops_tn')
import os
os.chdir(r'D:\tammapp\fieldops_tn')
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings'

import django
django.setup()

from users.models import CustomUser
from django.test import Client

# Test using client.login()
user = CustomUser.objects.create_user(
    email='testlog@example.com',
    first_name='Test',
    last_name='User',
    password='Password123!',
)

client = Client()
# Use Django's login method
logged_in = client.login(username=user.email, password='Password123!')
print(f'client.login() success: {logged_in}')

# Now make a request to /me/
response = client.get('/api/users/me/')
print(f'GET /me/ status: {response.status_code}')
print(f'Response data: {response.data}')