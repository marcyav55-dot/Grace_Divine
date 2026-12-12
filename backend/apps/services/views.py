from rest_framework import permissions, viewsets

from core.permissions import IsStaffOrReadOnly
from .models import Category, Product
from .serializers import CategorySerializer, ProductSerializer


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.all().order_by("name")
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = "slug"


class ProductViewSet(viewsets.ModelViewSet):
    """Lecture publique des produits ; gestion réservée au personnel."""

    queryset = Product.objects.select_related("category").prefetch_related("gallery_images")
    serializer_class = ProductSerializer
    permission_classes = [IsStaffOrReadOnly]
    filterset_fields = ["category", "is_service"]
    search_fields = ["name", "description"]
