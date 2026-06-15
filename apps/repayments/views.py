from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import extend_schema, extend_schema_view

from apps.accounts.permissions import IsAdminOrAgent, IsClient
from apps.credits.models import RepaymentSchedule
from apps.credits.serializers import RepaymentScheduleSerializer
from .models import Payment
from .serializers import PaymentSerializer, PaymentCreateSerializer


@extend_schema_view(
    post=extend_schema(
        summary="Enregistrer un paiement",
        description="Permet à un agent d'enregistrer un paiement et de marquer l'échéance comme payée.",
        tags=["Remboursements"],
    ),
)
class RecordPaymentView(generics.CreateAPIView):
    serializer_class = PaymentCreateSerializer
    permission_classes = [IsAuthenticated, IsAdminOrAgent]

    def perform_create(self, serializer):
        serializer.save(recorded_by=self.request.user)


@extend_schema_view(
    get=extend_schema(
        summary="Historique de mes paiements",
        description="Retourne l'historique des paiements de l'utilisateur connecté.",
        tags=["Remboursements"],
    ),
)
class ClientPaymentHistoryView(generics.ListAPIView):
    serializer_class = PaymentSerializer
    permission_classes = [IsAuthenticated, IsClient]

    def get_queryset(self):
        return Payment.objects.filter(
            schedule__loan__client=self.request.user,
        ).select_related('schedule')


@extend_schema_view(
    get=extend_schema(
        summary="Mon échéancier de remboursement",
        description="Retourne l'échéancier de remboursement de l'utilisateur connecté.",
        tags=["Remboursements"],
    ),
)
class RepaymentScheduleView(generics.ListAPIView):
    serializer_class = RepaymentScheduleSerializer
    permission_classes = [IsAuthenticated, IsClient]

    def get_queryset(self):
        return RepaymentSchedule.objects.filter(
            loan__client=self.request.user,
        ).select_related('loan')
