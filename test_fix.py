#!/usr/bin/env python
import sys
sys.path.insert(0, r'D:\tammapp\fieldops_tn')
import os
os.chdir(r'D:\tammapp\fieldops_tn')
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings'

import django
django.setup()

from users.models import CustomUser

# Test 1: User creation without first_name/last_name
print("=== Test 1: User creation without required fields ===")
try:
    user = CustomUser.objects.create_user(
        email='test@example.com',
        password='TestPass123!',
    )
    print(f'User created without first_name/last_name')
    print(f'  first_name: {user.first_name!r}')
    print(f'  last_name: {user.last_name!r}')
except ValueError as e:
    print(f'ValueError raised as expected: {e}')
except Exception as e:
    print(f'Other error: {type(e).__name__}: {e}')

# Test 2: User creation with all required fields
print("\n=== Test 2: User creation with required fields ===")
try:
    user2 = CustomUser.objects.create_user(
        email='test2@example.com',
        first_name='John',
        last_name='Doe',
        password='TestPass123!',
    )
    print(f'User created with fields: {user2.email}')
    print(f'  first_name: {user2.first_name!r}')
    print(f'  last_name: {user2.last_name!r}')
except Exception as e:
    print(f'Error: {type(e).__name__}: {e}')