from django.conf import settings
from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.core.exceptions import ValidationError as DjangoValidationError
from django.core.mail import send_mail
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from rest_framework import generics, permissions, serializers, status
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Notification
from .serializers import (ChangePasswordSerializer, NotificationSerializer, PasswordResetConfirmSerializer,
                          PasswordResetRequestSerializer, RegisterSerializer, UserSerializer)

User = get_user_model()


def tokens_for(user):
    refresh = RefreshToken.for_user(user)
    return {"access": str(refresh.access_token), "refresh": str(refresh)}


class ThrottledAuthView(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_scope = "auth"


class RegisterView(ThrottledAuthView):
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response({"user": UserSerializer(user, context={"request": request}).data, **tokens_for(user)},
                        status=status.HTTP_201_CREATED)


class LoginView(ThrottledAuthView):
    def post(self, request):
        identity = (request.data.get("email") or request.data.get("username") or "").strip()
        password = request.data.get("password") or ""
        if not identity or not password:
            raise serializers.ValidationError({"detail": "Enter your email and password."})
        account = User.objects.filter(email__iexact=identity).first() or User.objects.filter(username__iexact=identity).first()
        user = authenticate(request, username=account.username, password=password) if account else None
        if user is None or not user.is_active:
            return Response({"detail": "Incorrect email or password."}, status=status.HTTP_401_UNAUTHORIZED)
        return Response({"user": UserSerializer(user, context={"request": request}).data, **tokens_for(user)})


class LogoutView(APIView):
    def post(self, request):
        token = request.data.get("refresh")
        if token:
            try:
                RefreshToken(token).blacklist()
            except TokenError:
                pass
        return Response(status=status.HTTP_204_NO_CONTENT)


class MeView(APIView):
    parser_classes = [JSONParser, MultiPartParser, FormParser]

    def get(self, request):
        return Response(UserSerializer(request.user, context={"request": request}).data)

    def patch(self, request):
        data = request.data
        if hasattr(data, "getlist"):  # multipart: expand "profile.x" keys
            nested, flat = {}, {}
            for key in data:
                if key.startswith("profile."):
                    nested[key.split(".", 1)[1]] = data[key]
                else:
                    flat[key] = data[key]
            if nested:
                flat["profile"] = nested
            data = flat
        serializer = UserSerializer(request.user, data=data, partial=True, context={"request": request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(UserSerializer(request.user, context={"request": request}).data)

    def delete(self, request):
        if not request.user.check_password(request.data.get("password", "")):
            return Response({"detail": "Enter your password to delete your account."}, status=400)
        request.user.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class ChangePasswordView(APIView):
    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        request.user.set_password(serializer.validated_data["new_password"])
        request.user.save()
        return Response({"detail": "Password updated.", **tokens_for(request.user)})


class PasswordResetRequestView(ThrottledAuthView):
    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = User.objects.filter(email__iexact=serializer.validated_data["email"], is_active=True).first()
        if user:
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = default_token_generator.make_token(user)
            link = f"{settings.FRONTEND_URL}/reset-password?uid={uid}&token={token}"
            send_mail("Reset your InterViva AI password",
                      f"Hi {user.first_name or 'there'},\n\nUse this link to choose a new password. "
                      f"It expires in one hour:\n{link}\n\nIf you did not ask for this, you can ignore this email.",
                      settings.DEFAULT_FROM_EMAIL, [user.email], fail_silently=True)
        # Same response whether or not the account exists, to avoid account enumeration.
        return Response({"detail": "If an account exists for that email, a reset link has been sent."})


class PasswordResetConfirmView(ThrottledAuthView):
    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        d = serializer.validated_data
        try:
            user = User.objects.get(pk=force_str(urlsafe_base64_decode(d["uid"])))
        except (User.DoesNotExist, ValueError, TypeError, OverflowError):
            user = None
        if user is None or not default_token_generator.check_token(user, d["token"]):
            return Response({"detail": "This reset link is invalid or has expired. Request a new one."}, status=400)
        try:
            validate_password(d["password"], user)
        except DjangoValidationError as exc:
            raise serializers.ValidationError({"password": list(exc.messages)})
        user.set_password(d["password"])
        user.save()
        return Response({"detail": "Password updated. You can now sign in."})


class NotificationListView(generics.ListAPIView):
    serializer_class = NotificationSerializer
    pagination_class = None

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)[:30]


class NotificationReadAllView(APIView):
    def post(self, request):
        Notification.objects.filter(user=request.user, read=False).update(read=True)
        return Response({"detail": "All notifications marked as read."})


class NotificationReadView(APIView):
    def post(self, request, pk):
        Notification.objects.filter(user=request.user, pk=pk).update(read=True)
        return Response(status=status.HTTP_204_NO_CONTENT)
