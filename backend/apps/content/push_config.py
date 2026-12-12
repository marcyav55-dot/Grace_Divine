from django.conf import settings
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response


@api_view(["GET"])
@permission_classes([AllowAny])
def push_public_config(request):
    public_key = getattr(settings, "VAPID_PUBLIC_KEY", None)
    if not public_key:
        return Response(
            {"detail": "Les notifications push ne sont pas configurées."},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )
    return Response({"vapid_public_key": public_key})
