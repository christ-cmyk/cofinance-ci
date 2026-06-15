from datetime import date, timedelta
from django.db.models import Count, Sum, Q
from django.utils import timezone
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import serializers
from apps.accounts.permissions import IsAdmin
from apps.credits.models import LoanApplication, RepaymentSchedule
from apps.repayments.models import Payment
from apps.insurance.models import Subscription
from apps.chat.models import Conversation, Message


class DashboardStatsView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    @extend_schema(
        summary="Statistiques du tableau de bord",
        description="Retourne les indicateurs clés (KPI) pour l'administration : crédits, remboursements, assurances, support.",
        responses={200: inline_serializer(
            name='DashboardStats',
            fields={
                'loans': serializers.DictField(),
                'repayments': serializers.DictField(),
                'insurance': serializers.DictField(),
                'support': serializers.DictField(),
            },
        )},
        tags=["Administration"],
    )
    def get(self, request, *args, **kwargs):
        now = timezone.now()
        first_of_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

        loans = LoanApplication.objects.aggregate(
            total=Count('id'),
            total_amount=Sum('amount'),
        )
        loans_by_status = LoanApplication.objects.values('status').annotate(
            count=Count('id')
        )
        loans_this_month = LoanApplication.objects.filter(
            submitted_at__gte=first_of_month
        ).aggregate(count=Count('id'), amount=Sum('amount'))

        overdue_count = RepaymentSchedule.objects.filter(
            is_paid=False,
            due_date__lt=date.today(),
        ).count()

        total_due = RepaymentSchedule.objects.filter(
            due_date__gte=first_of_month
        ).aggregate(total=Sum('amount_due'))['total'] or 0

        collected_this_month = Payment.objects.filter(
            paid_at__gte=first_of_month
        ).aggregate(total=Sum('amount_paid'))['total'] or 0

        recovery_rate = 0
        if total_due > 0:
            recovery_rate = round((collected_this_month / total_due) * 100, 1)

        active_subs = Subscription.objects.filter(is_active=True).count()
        expiring_soon = Subscription.objects.filter(
            is_active=True,
            end_date__lte=date.today() + timedelta(days=15),
        ).count()

        open_convs = Conversation.objects.filter(
            status__in=['OPEN', 'ASSIGNED']
        ).count()
        unassigned = Conversation.objects.filter(
            status='OPEN', agent__isnull=True
        ).count()

        return Response({
            'loans': {
                'total': loans['total'],
                'total_amount': str(loans['total_amount'] or 0),
                'by_status': {s['status']: s['count'] for s in loans_by_status},
                'this_month': {
                    'count': loans_this_month['count'],
                    'amount': str(loans_this_month['amount'] or 0),
                },
            },
            'repayments': {
                'recovery_rate': recovery_rate,
                'overdue_count': overdue_count,
                'collected_this_month': str(collected_this_month),
            },
            'insurance': {
                'active_subscriptions': active_subs,
                'expiring_soon': expiring_soon,
            },
            'support': {
                'open_conversations': open_convs,
                'unassigned': unassigned,
            },
        })
