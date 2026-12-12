from rest_framework import viewsets

from core.permissions import IsStaffOrReadOnly
from .models import Product
from .serializers import ProductSerializer


class ProductViewSet(viewsets.ModelViewSet):
    """Lecture publique des produits ; gestion réservée au personnel."""

    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [IsStaffOrReadOnly]
    filterset_fields = ["category", "is_service"]
    search_fields = ["name", "description"]
