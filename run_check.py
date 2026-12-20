import os
import django

# Set up Django
os.environ['DJANGO_SETTINGS_MODULE'] = 'fieldops_tn.settings'
import django
django.setup()

# Now we can use Django
from django.conf import settings

print('DEBUG:', settings.DEBUG)
print('ALLOWED_HOSTS:', settings.ALLOWED_HOSTS)
print('INSTALLED_APPS:', [a for a in settings.INSTALLED_APPS if 'auth' in a.lower() or 'user' in a.lower() or 'rest' in a.lower() or 'simplejwt' in a or 'users' in a or 'api' in a])
print('MIDDLEWARE:', settings.MIDDLEWARE[:3])
print('DATABASES:', settings.DATABASES)
print('INSTALLED_APPS count:', len(settings.INSTALLED_APPS))
" 2>&1