from rest_framework import serializers
from django.contrib.auth import get_user_model

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """Sérialiseur pour les données utilisateur."""

    class Meta:
        model = User
        fields = ("id", "username", "email", "role", "phone")


class RegisterSerializer(serializers.ModelSerializer):
    """Inscription publique : le rôle est toujours attribué côté serveur."""

    class Meta:
        model = User
        fields = ("username", "email", "password")
        extra_kwargs = {"password": {"write_only": True}}

    def create(self, validated_data):
        # Ne jamais accepter un rôle fourni par le client.
        return User.objects.create_user(role="client", **validated_data)
