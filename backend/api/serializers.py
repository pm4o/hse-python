from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import Comment, CommentLike, Post, PostLike

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False, allow_blank=False)

    class Meta:
        model = User
        fields = ["id", "username", "password", "first_name", "last_name", "email"]
        read_only_fields = ["id"]

    def validate(self, attrs):
        if self.instance is None and not attrs.get("password"):
            raise serializers.ValidationError({"password": "This field is required."})
        return attrs

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)
        for k, v in validated_data.items():
            setattr(instance, k, v)
        if password:
            instance.set_password(password)
        instance.save()
        return instance


class PostSerializer(serializers.ModelSerializer):
    author = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = Post
        fields = ["id", "author", "title", "body", "created_at"]
        read_only_fields = ["id", "author", "created_at"]


class CommentSerializer(serializers.ModelSerializer):
    author = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = Comment
        fields = ["id", "post", "author", "body", "created_at"]
        read_only_fields = ["id", "author", "created_at"]


class PostLikeSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = PostLike
        fields = ["id", "user", "post"]
        read_only_fields = ["id", "user"]

    def validate(self, attrs):
        request = self.context["request"]
        if PostLike.objects.filter(user=request.user, post=attrs["post"]).exists():
            raise serializers.ValidationError({"post": "Like already exists."})
        return attrs


class CommentLikeSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = CommentLike
        fields = ["id", "user", "comment"]
        read_only_fields = ["id", "user"]

    def validate(self, attrs):
        request = self.context["request"]
        if CommentLike.objects.filter(user=request.user, comment=attrs["comment"]).exists():
            raise serializers.ValidationError({"comment": "Like already exists."})
        return attrs