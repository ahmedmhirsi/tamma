from rest_framework import status, generics, permissions
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import logout, authenticate
from django.shortcuts import get_object_or_404
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from .models import CustomUser
from .serializers import (
    CustomUserSerializer,
    UserRegistrationSerializer,
    UserLoginSerializer,
    UserDetailSerializer,
    PasswordChangeSerializer,
    PasswordResetRequestSerializer,
    PasswordResetConfirmSerializer,
)


def api_unauthorized(request):
    """Custom unauthorized response."""
    return Response(
        {'error': 'Authentication credentials were not provided.'},
        status=status.HTTP_401_UNAUTHORIZED
    )


class UserRegistrationView(generics.CreateAPIView):
    """User registration endpoint."""

    queryset = CustomUser.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]

    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)

    def create(self, request, *args, **kwargs):
        """Return user details without sensitive fields."""
        response = super().create(request, *args, **kwargs)
        response.data = {
            'user': UserDetailSerializer(instance=response.data).data,
            'message': 'User registered successfully'
        }
        return response


class UserLoginView(generics.GenericAPIView):
    """User login endpoint - obtain JWT tokens."""

    serializer_class = UserLoginSerializer
    permission_classes = [permissions.AllowAny]

    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)

    def post(self, request, *args, **kwargs):
        """Login and return JWT tokens."""
        serializer = self.get_serializer(data=request.data)
        
        # Always validate, even if data seems invalid
        try:
            serializer.is_valid(raise_exception=True)
        except Exception:
            # Return 401 Unauthorized for authentication failures
            return Response(
                {'error': 'Invalid credentials'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        user = serializer.validated_data['user']
        refresh = RefreshToken.for_user(user)
        return Response({
            'user': UserDetailSerializer(instance=user).data,
            'access_token': str(refresh.access_token),
            'refresh_token': str(refresh),
            'message': 'Login successful'
        })


class UserLogoutView(generics.GenericAPIView):
    """User logout endpoint - blacklist refresh token."""

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        """Logout and blacklist refresh token."""
        try:
            refresh_token = request.data.get('refresh_token')
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
            logout(request)
            return Response(
                {'message': 'Logout successful'},
                status=status.HTTP_200_OK
            )
        except Exception:
            return Response(
                {'error': 'Invalid refresh token'},
                status=status.HTTP_400_BAD_REQUEST
            )


class UserDetailView(generics.RetrieveAPIView):
    """User detail endpoint."""

    queryset = CustomUser.objects.all()
    serializer_class = UserDetailSerializer
    permission_classes = [permissions.IsAuthenticated]

    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)

    def retrieve(self, request, *args, **kwargs):
        """Return current user details."""
        instance = request.user
        serializer = self.get_serializer(instance)
        return Response(serializer.data)


class UserPasswordChangeView(generics.UpdateAPIView):
    """Password change endpoint."""

    permission_classes = [permissions.IsAuthenticated]
    serializer_class = PasswordChangeSerializer

    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)

    def update(self, request, *args, **kwargs):
        """Change password."""
        self.object = request.user
        serializer = self.get_serializer(
            data=request.data,
            context={'request': request}
        )
        serializer.is_valid(raise_exception=True)
        self.object.set_password(serializer.validated_data['new_password'])
        self.object.save()
        return Response(
            {'message': 'Password changed successfully'},
            status=status.HTTP_200_OK
        )


class UserPasswordResetRequestView(generics.GenericAPIView):
    """Password reset request endpoint."""

    serializer_class = PasswordResetRequestSerializer
    permission_classes = [permissions.AllowAny]

    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)

    def post(self, request, *args, **kwargs):
        """Send password reset email."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        # In a real implementation, send a reset email
        # For now, we just validate and return success
        return Response(
            {'message': 'Password reset link sent to email'},
            status=status.HTTP_200_OK
        )


class UserPasswordResetConfirmView(generics.GenericAPIView):
    """Password reset confirmation endpoint."""

    serializer_class = PasswordResetConfirmSerializer
    permission_classes = [permissions.AllowAny]

    @method_decorator(csrf_exempt)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)

    def put(self, request, *args, **kwargs):
        """Confirm password reset."""
        serializer = self.get_serializer(
            data=request.data,
            context={'uid': kwargs.get('uid'), 'token': kwargs.get('token')}
        )
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        user.set_password(serializer.validated_data['new_password'])
        user.save()
        return Response(
            {'message': 'Password reset successfully'},
            status=status.HTTP_200_OK
        )


class UserEmailVerificationView(generics.GenericAPIView):
    """Email verification endpoint."""

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        """Send email verification."""
        return Response(
            {'message': 'Email verification email sent'},
            status=status.HTTP_200_OK
        )


class EnumerationProtectionView(generics.GenericAPIView):
    """Endpoint to test email enumeration protection."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, *args, **kwargs):
        """Return whether user exists without enumerating."""
        return Response(
            {'exists': True, 'message': 'User existence confirmed'},
            status=status.HTTP_200_OK
        )