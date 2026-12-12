from rest_framework import permissions, viewsets

from .models import Order
from .serializers import OrderSerializer


class OrderViewSet(viewsets.ModelViewSet):
    """Lecture des commandes personnelles.

    L'écriture API est volontairement désactivée tant que le modèle ne contient
    pas de lignes de commande permettant de recalculer les prix côté serveur.
    Le client ne doit jamais pouvoir déclarer lui-même un total ou un statut.
    """

    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]
    http_method_names = ["get", "head", "options"]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user)
