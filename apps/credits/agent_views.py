from django.shortcuts import get_object_or_404, redirect, render
from django.views import View
from django.views.generic import ListView, DetailView
from django.contrib import messages
from apps.accounts.middleware import AgentRequiredMixin
from .models import LoanApplication, RepaymentSchedule
from apps.repayments.models import Payment


class AgentLoanListView(AgentRequiredMixin, ListView):
    model = LoanApplication
    template_name = 'agent/loans/list.html'
    context_object_name = 'loans'

    def get_queryset(self):
        qs = LoanApplication.objects.all().select_related('client', 'agent')
        status = self.request.GET.get('status')
        if status:
            qs = qs.filter(status=status)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['active_tab'] = 'loans'
        ctx['current_filter'] = self.request.GET.get('status', '')
        return ctx


class AgentLoanDetailView(AgentRequiredMixin, DetailView):
    model = LoanApplication
    template_name = 'agent/loans/detail.html'
    context_object_name = 'loan'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['active_tab'] = 'loans'
        return ctx


class AgentLoanUpdateStatusView(AgentRequiredMixin, View):
    def post(self, request, pk):
        loan = get_object_or_404(LoanApplication, pk=pk)
        new_status = request.POST.get('status')
        if new_status in dict(LoanApplication.Status.choices):
            loan.status = new_status
            if new_status == 'APPROVED' and not loan.agent:
                loan.agent = request.user
            loan.save()

            from apps.notifications.models import Notification
            Notification.objects.create(
                recipient=loan.client,
                title=f'Statut mis à jour : {loan.get_status_display()}',
                message=f'Votre demande de crédit #{loan.id} est maintenant "{loan.get_status_display()}".',
                notif_type='CREDIT_STATUS',
                related_object_id=loan.id,
            )

            messages.success(request, f'Statut mis à jour : {loan.get_status_display()}')
        return redirect('agent-loan-detail', pk=loan.id)
