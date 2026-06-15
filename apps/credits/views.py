from django.contrib.auth import get_user_model
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, extend_schema_view

from apps.accounts.permissions import IsAdmin, IsAdminOrAgent, IsClient
from .models import LoanApplication
from .serializers import (
    LoanApplicationSerializer,
    LoanApplicationCreateSerializer,
    LoanApplicationStatusSerializer,
)

User = get_user_model()


@extend_schema_view(
    post=extend_schema(
        summary="Soumettre une demande de crédit",
        description="Permet à un client de soumettre une nouvelle demande de crédit.",
        tags=["Crédits"],
    ),
)
class LoanApplicationCreateView(generics.CreateAPIView):
    serializer_class = LoanApplicationCreateSerializer
    permission_classes = [IsAuthenticated, IsClient]

    def perform_create(self, serializer):
        serializer.save(client=self.request.user)


@extend_schema_view(
    get=extend_schema(
        summary="Mes demandes de crédit",
        description="Retourne la liste des demandes de crédit de l'utilisateur connecté.",
        tags=["Crédits"],
    ),
)
class MyLoanListView(generics.ListAPIView):
    serializer_class = LoanApplicationSerializer
    permission_classes = [IsAuthenticated, IsClient]

    def get_queryset(self):
        return LoanApplication.objects.filter(client=self.request.user)


@extend_schema_view(
    get=extend_schema(
        summary="Détail d'une demande de crédit",
        description="Retourne les détails d'une demande de crédit spécifique.",
        tags=["Crédits"],
    ),
)
class LoanApplicationDetailView(generics.RetrieveAPIView):
    serializer_class = LoanApplicationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == 'CLIENT':
            return LoanApplication.objects.filter(client=user)
        return LoanApplication.objects.all()


@extend_schema_view(
    patch=extend_schema(
        summary="Mettre à jour le statut d'une demande",
        description="Permet à un agent ou admin de changer le statut d'une demande de crédit.",
        tags=["Crédits"],
    ),
)
class LoanApplicationUpdateStatusView(generics.UpdateAPIView):
    serializer_class = LoanApplicationStatusSerializer
    permission_classes = [IsAuthenticated, IsAdminOrAgent]

    def get_queryset(self):
        return LoanApplication.objects.all()

    def update(self, request, *args, **kwargs):
        loan = self.get_object()
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        new_status = serializer.validated_data['status']
        loan.status = new_status
        if new_status == LoanApplication.Status.APPROVED:
            loan.agent = request.user
        loan.save(update_fields=['status', 'agent', 'updated_at'])
        return Response(LoanApplicationSerializer(loan).data)


@extend_schema_view(
    get=extend_schema(
        summary="Liste complète des demandes (admin)",
        description="Retourne toutes les demandes de crédit avec filtres. Accès réservé aux administrateurs.",
        tags=["Administration"],
    ),
)
class LoanListAdminView(generics.ListAPIView):
    queryset = LoanApplication.objects.all()
    serializer_class = LoanApplicationSerializer
    permission_classes = [IsAuthenticated, IsAdmin]
