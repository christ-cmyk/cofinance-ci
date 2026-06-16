from decimal import Decimal
from datetime import date
from django.shortcuts import redirect, render
from django.views import View
from django.contrib import messages
from apps.accounts.middleware import AgentRequiredMixin
from apps.credits.models import LoanApplication, RepaymentSchedule
from .models import Payment


class AgentPaymentRecordView(AgentRequiredMixin, View):
    template_name = 'agent/payments/record.html'

    def get(self, request):
        ctx = {
            'active_tab': 'payments',
            'disbursed_loans': LoanApplication.objects.filter(
                status='DISBURSED'
            ).select_related('client'),
            'recent_payments': Payment.objects.order_by('-paid_at')[:10].select_related('schedule__loan'),
        }
        return render(request, self.template_name, ctx)

    def post(self, request):
        loan_id = request.POST.get('loan_id')
        schedule_id = request.POST.get('schedule_id')
        amount_paid = request.POST.get('amount_paid')
        payment_method = request.POST.get('payment_method')

        schedule = RepaymentSchedule.objects.get(id=schedule_id, loan_id=loan_id)

        penalty = Decimal('0')
        if schedule.due_date < date.today() and not schedule.is_paid:
            overdue_days = (date.today() - schedule.due_date).days
            penalty = schedule.amount_due * Decimal('0.02') * overdue_days

        Payment.objects.create(
            schedule=schedule,
            amount_paid=Decimal(amount_paid),
            recorded_by=request.user,
            payment_method=payment_method,
            penalty=penalty,
        )
        schedule.is_paid = True
        schedule.save(update_fields=['is_paid'])

        from apps.notifications.models import Notification
        Notification.objects.create(
            recipient=schedule.loan.client,
            title='Paiement enregistré',
            message=f'Un paiement de {amount_paid} FCFA a été enregistré pour votre crédit #{schedule.loan.id}.',
            notif_type='PAYMENT',
            related_object_id=schedule.loan_id,
        )

        messages.success(request, 'Paiement enregistré avec succès')
        return redirect('agent-payment-record')
