from rest_framework import serializers

from .models import ContactMessage


class ContactMessageSerializer(serializers.ModelSerializer):
    nom = serializers.CharField(max_length=150, trim_whitespace=True)
    telephone = serializers.RegexField(
        regex=r"^[0-9+()\-\s]{7,30}$",
        error_messages={"invalid": "Numéro de téléphone invalide."},
    )
    message = serializers.CharField(max_length=5000, trim_whitespace=True)

    class Meta:
        model = ContactMessage
        fields = ("id", "nom", "telephone", "message", "created_at")
        read_only_fields = ("id", "created_at")

    def validate_message(self, value):
        if len(value.strip()) < 5:
            raise serializers.ValidationError("Le message est trop court.")
        return value.strip()
