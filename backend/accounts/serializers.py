from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import Notification, UserProfile

User = get_user_model()


class ProfileSerializer(serializers.ModelSerializer):
    avatar_url = serializers.SerializerMethodField()
    skills_list = serializers.SerializerMethodField()

    class Meta:
        model = UserProfile
        fields = ["avatar", "avatar_url", "education", "university", "field_of_study", "skills", "skills_list",
                  "experience_level", "work_experience", "target_role", "industry", "career_goals", "location",
                  "theme", "email_notifications", "practice_reminders", "weekly_summary",
                  "save_answer_text", "allow_ai_processing"]
        extra_kwargs = {"avatar": {"write_only": True, "required": False}}

    def get_avatar_url(self, obj):
        if not obj.avatar:
            return None
        request = self.context.get("request")
        return request.build_absolute_uri(obj.avatar.url) if request else obj.avatar.url

    def get_skills_list(self, obj):
        return obj.skill_list()

    def validate_avatar(self, file):
        if file.size > 2 * 1024 * 1024:
            raise serializers.ValidationError("Profile picture must be 2 MB or smaller.")
        if getattr(file, "content_type", "") not in {"image/jpeg", "image/png", "image/webp"}:
            raise serializers.ValidationError("Use a JPG, PNG or WebP image.")
        return file


class UserSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(required=False, allow_blank=True, max_length=150)
    profile = ProfileSerializer(required=False)

    class Meta:
        model = User
        fields = ["id", "email", "full_name", "date_joined", "profile"]
        read_only_fields = ["id", "date_joined"]

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data["full_name"] = instance.get_full_name() or instance.email.split("@")[0]
        return data

    def validate_email(self, value):
        value = value.strip().lower()
        qs = User.objects.filter(email__iexact=value)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("An account with this email already exists.")
        return value

    def update(self, instance, validated_data):
        profile_data = validated_data.pop("profile", None)
        full_name = validated_data.pop("full_name", None)
        if full_name is not None:
            first, _, last = full_name.strip().partition(" ")
            instance.first_name, instance.last_name = first[:150], last[:150]
        if "email" in validated_data:
            instance.email = instance.username = validated_data["email"]
        instance.save()
        if profile_data:
            ProfileSerializer(instance.profile, context=self.context).update(instance.profile, profile_data)
        return instance


class RegisterSerializer(serializers.Serializer):
    full_name = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, style={"input_type": "password"})
    target_role = serializers.CharField(max_length=120, required=False, allow_blank=True)

    def validate_email(self, value):
        value = value.strip().lower()
        if User.objects.filter(email__iexact=value).exists() or User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError("An account with this email already exists.")
        return value

    def validate_full_name(self, value):
        if len(value.strip()) < 2:
            raise serializers.ValidationError("Enter your full name.")
        return value.strip()

    def validate(self, attrs):
        probe = User(username=attrs["email"], email=attrs["email"], first_name=attrs["full_name"].split(" ")[0])
        validate_password(attrs["password"], probe)
        return attrs

    def create(self, validated):
        first, _, last = validated["full_name"].partition(" ")
        user = User.objects.create_user(username=validated["email"], email=validated["email"],
                                        password=validated["password"], first_name=first, last_name=last)
        if validated.get("target_role"):
            user.profile.target_role = validated["target_role"]
            user.profile.save(update_fields=["target_role"])
        return user


class ChangePasswordSerializer(serializers.Serializer):
    current_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True)

    def validate_current_password(self, value):
        if not self.context["request"].user.check_password(value):
            raise serializers.ValidationError("Your current password is incorrect.")
        return value

    def validate(self, attrs):
        validate_password(attrs["new_password"], self.context["request"].user)
        if attrs["new_password"] == attrs["current_password"]:
            raise serializers.ValidationError({"new_password": "Choose a password you have not used on this account."})
        return attrs


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()


class PasswordResetConfirmSerializer(serializers.Serializer):
    uid = serializers.CharField()
    token = serializers.CharField()
    password = serializers.CharField(write_only=True)


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ["id", "title", "body", "link", "read", "created_at"]
