from django.db import models
from django.contrib.auth.models import UserManager
from django.contrib.auth.base_user import AbstractBaseUser
from django.utils.translation import gettext_lazy as _


class CustomUserManager(UserManager):
    """Custom user manager with email-based authentication.

    Extends Django's UserManager to support email-based authentication
    while maintaining compatibility with Django's migration system.
    """

    def _create_user(self, email, password, **extra_fields):
        """Create and save a user with email."""
        if not email:
            raise ValueError('The email address must be set')
        email = self.normalize_email(email)
        email = email.lower()
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra_fields):
        """Create and save a regular user."""
        extra_fields.setdefault('is_staff', False)
        extra_fields.setdefault('is_superuser', False)
        
        # Validate required fields
        required_fields = getattr(self.model, 'REQUIRED_FIELDS', [])
        for field in required_fields:
            if not extra_fields.get(field):
                raise ValueError(f'{field} is required')
        
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email, password, **extra_fields):
        """Create and save a superuser."""
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')
        return self._create_user(email, password, **extra_fields)


class CustomUser(AbstractBaseUser):
    """Custom user model with email-based authentication."""
    email = models.EmailField(unique=True)
    first_name = models.CharField(max_length=150, blank=True)
    last_name = models.CharField(max_length=150, blank=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)
    date_joined = models.DateTimeField(auto_now_add=True)

    objects = CustomUserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']

    class Meta:
        db_table = 'users'
        verbose_name = 'user'
        verbose_name_plural = 'users'
        ordering = ['-date_joined']

    def __str__(self):
        return self.email

    def get_full_name(self):
        """Return the user's full name."""
        full_name = f'{self.first_name} {self.last_name}'.strip()
        return full_name if full_name else self.email

    def get_short_name(self):
        """Return the user's short name."""
        return self.first_name or self.last_name or self.email

    def get_absolute_url(self):
        """Return the URL to get user detail."""
        from django.urls import reverse
        return reverse('users:detail', kwargs={'pk': self.pk})

    @property
    def is_anonymous(self):
        """Always return False for authenticated users."""
        return False