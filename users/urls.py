from django.urls import path
from . import views

app_name = 'users'

urlpatterns = [
    # Authentication
    path('register/', views.UserRegistrationView.as_view(), name='register'),
    path('login/', views.UserLoginView.as_view(), name='login'),
    path('logout/', views.UserLogoutView.as_view(), name='logout'),

    # User management
    path('me/', views.UserDetailView.as_view(), name='detail'),
    path('password/change/', views.UserPasswordChangeView.as_view(), name='password_change'),
    path('password/reset/request/', views.UserPasswordResetRequestView.as_view(), name='password_reset_request'),
    path('password/reset/confirm/<uid>/<token>/', views.UserPasswordResetConfirmView.as_view(), name='password_reset_confirm'),

    # Security
    path('enumeration-protection/', views.EnumerationProtectionView.as_view(), name='enumeration_protection'),
]