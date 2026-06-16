from datetime import date, timedelta
from django.db.models import Count, Sum, Q
from django.utils import timezone
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView, ListView
from django.shortcuts import render
from apps.accounts.middleware import ClientRequiredMixin, AgentRequiredMixin, AdminRequiredMixin
from apps.credits.models import LoanApplication, RepaymentSchedule
from apps.repayments.models import Payment
from apps.insurance.models import Subscription
from apps.chat.models import Conversation, Message
from apps.notifications.models import Notification


class ClientDashboardView(ClientRequiredMixin, TemplateView):
    template_name = 'client/dashboard.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        user = self.request.user

        current_loan = LoanApplication.objects.filter(
            client=user, status__in=['APPROVED', 'DISBURSED']
        ).order_by('-submitted_at').first()
        ctx['current_loan'] = current_loan

        next_payment = RepaymentSchedule.objects.filter(
            loan__client=user, is_paid=False
        ).order_by('due_date').first()
        ctx['next_payment'] = next_payment

        ctx['active_insurance_count'] = Subscription.objects.filter(
            client=user, is_active=True
        ).count()

        ctx['active_tab'] = 'dashboard'
        ctx['unread_count'] = Notification.objects.filter(
            recipient=user, is_read=False
        ).count()

        ctx['recent_loans'] = LoanApplication.objects.filter(
            client=user
        ).order_by('-submitted_at')[:3]

        today = date.today()
        months, data = [], []
        for i in range(6):
            m = today.month - i
            y = today.year
            while m <= 0:
                m += 12
                y -= 1
            total = Payment.objects.filter(
                schedule__loan__client=user,
                paid_at__year=y,
                paid_at__month=m,
            ).aggregate(total=Sum('amount_paid'))['total'] or 0
            months.append(date(y, m, 1).strftime('%b'))
            data.append(float(total))
        months.reverse()
        data.reverse()
        ctx['repayment_labels'] = months
        ctx['repayment_data'] = data

        return ctx


class AgentDashboardView(AgentRequiredMixin, TemplateView):
    template_name = 'agent/dashboard.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['active_tab'] = 'dashboard'
        ctx['total_loans'] = LoanApplication.objects.count()
        ctx['analyzing_count'] = LoanApplication.objects.filter(status='ANALYZING').count()
        ctx['open_conversations'] = Conversation.objects.filter(
            status__in=['OPEN', 'ASSIGNED']
        ).count()
        ctx['recent_loans'] = LoanApplication.objects.order_by('-submitted_at')[:10]

        ctx['unassigned_conversations'] = Conversation.objects.filter(
            status='OPEN', agent__isnull=True
        ).prefetch_related('client')

        return ctx


class AdminDashboardView(AdminRequiredMixin, TemplateView):
    template_name = 'admin_panel/dashboard.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        now = timezone.now()
        first_of_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

        from django.contrib.auth import get_user_model
        User = get_user_model()
        users = User.objects.aggregate(
            total=Count('id'),
            clients=Count('id', filter=Q(role='CLIENT')),
            agents=Count('id', filter=Q(role='AGENT')),
        )

        loans = LoanApplication.objects.aggregate(
            total=Count('id'),
            total_amount=Sum('amount'),
        )
        loans_by_status = {}
        for item in LoanApplication.objects.values('status').annotate(count=Count('id')):
            loans_by_status[item['status']] = item['count']
        loans_this_month = LoanApplication.objects.filter(
            submitted_at__gte=first_of_month
        ).count()

        overdue_count = RepaymentSchedule.objects.filter(
            is_paid=False, due_date__lt=date.today()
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

        ctx['active_tab'] = 'dashboard'
        ctx['stats'] = {
            'users': {
                'total': users['total'],
                'clients': users['clients'],
                'agents': users['agents'],
            },
            'loans': {
                'total': loans['total'],
                'total_amount': str(loans['total_amount'] or 0),
                'by_status': loans_by_status,
                'this_month': loans_this_month,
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
        }

        ctx['recent_loans'] = LoanApplication.objects.order_by('-submitted_at')[:5]
        ctx['open_convs'] = Conversation.objects.filter(
            status__in=['OPEN', 'ASSIGNED']
        ).select_related('client')[:5]

        today = date.today()
        months = []
        loans_chart_data = []
        recovery_chart_data = []
        for i in range(6):
            m = today.month - i
            y = today.year
            while m <= 0:
                m += 12
                y -= 1
            month_start = date(y, m, 1)
            months.append(month_start.strftime('%b %Y'))

            count = LoanApplication.objects.filter(
                submitted_at__year=y, submitted_at__month=m
            ).count()
            loans_chart_data.append(count)

            month_due = RepaymentSchedule.objects.filter(
                due_date__year=y, due_date__month=m
            ).aggregate(total=Sum('amount_due'))['total'] or 0
            month_collected = Payment.objects.filter(
                paid_at__year=y, paid_at__month=m
            ).aggregate(total=Sum('amount_paid'))['total'] or 0
            rate = 0
            if month_due > 0:
                rate = round((month_collected / month_due) * 100, 1)
            recovery_chart_data.append(rate)

        months.reverse()
        loans_chart_data.reverse()
        recovery_chart_data.reverse()
        ctx['chart_labels'] = months
        ctx['loans_chart_data'] = loans_chart_data
        ctx['recovery_chart_data'] = recovery_chart_data

        return ctx
