from rest_framework import generics
from rest_framework.permissions import AllowAny, IsAuthenticated
from drf_spectacular.utils import extend_schema, extend_schema_view

from apps.accounts.permissions import IsClient
from .models import InsuranceProduct, Subscription
from .serializers import InsuranceProductSerializer, SubscriptionSerializer, SubscribeSerializer


@extend_schema_view(
    get=extend_schema(
        summary="Liste des produits d'assurance",
        description="Retourne le catalogue des produits d'assurance disponibles.",
        tags=["Assurance"],
    ),
)
class InsuranceProductListView(generics.ListAPIView):
    queryset = InsuranceProduct.objects.all()
    serializer_class = InsuranceProductSerializer
    permission_classes = [AllowAny]


@extend_schema_view(
    post=extend_schema(
        summary="Souscrire à une assurance",
        description="Permet à un client de souscrire à un produit d'assurance.",
        tags=["Assurance"],
    ),
)
class SubscribeView(generics.CreateAPIView):
    serializer_class = SubscribeSerializer
    permission_classes = [IsAuthenticated, IsClient]

    def perform_create(self, serializer):
        serializer.save(client=self.request.user)


@extend_schema_view(
    get=extend_schema(
        summary="Mes souscriptions",
        description="Retourne la liste des assurances souscrites par l'utilisateur connecté.",
        tags=["Assurance"],
    ),
)
class MySubscriptionsView(generics.ListAPIView):
    serializer_class = SubscriptionSerializer
    permission_classes = [IsAuthenticated, IsClient]

    def get_queryset(self):
        return Subscription.objects.filter(client=self.request.user).select_related('product')
