from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View
from django.views.generic import ListView, DetailView, CreateView
from django.urls import reverse_lazy
from apps.accounts.middleware import ClientRequiredMixin
from .models import LoanApplication, RepaymentSchedule


class ClientCreditListView(ClientRequiredMixin, ListView):
    model = LoanApplication
    template_name = 'client/credits/list.html'
    context_object_name = 'loans'

    def get_queryset(self):
        qs = LoanApplication.objects.filter(client=self.request.user)
        status = self.request.GET.get('status')
        if status:
            qs = qs.filter(status=status)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['active_tab'] = 'credits'
        ctx['current_filter'] = self.request.GET.get('status', '')
        return ctx


class ClientCreditApplyView(ClientRequiredMixin, View):
    template_name = 'client/credits/apply.html'

    def get(self, request):
        return render(request, self.template_name, {'active_tab': 'apply'})

    def post(self, request):
        from decimal import Decimal
        amount = request.POST.get('amount')
        purpose = request.POST.get('purpose')
        documents = request.FILES.get('documents')

        if not amount or not purpose:
            return render(request, self.template_name, {
                'active_tab': 'apply', 'error': 'Tous les champs sont obligatoires',
            })

        loan = LoanApplication.objects.create(
            client=request.user,
            amount=Decimal(amount),
            purpose=purpose,
            documents=documents,
        )
        from .services import calculate_eligibility_score
        loan.eligibility_score = calculate_eligibility_score(loan)
        loan.save(update_fields=['eligibility_score'])

        from apps.notifications.models import Notification
        Notification.objects.create(
            recipient=request.user,
            title='Demande soumise avec succès',
            message=f'Votre demande de crédit de {amount} FCFA a été soumise et est en cours de traitement.',
            notif_type='CREDIT_STATUS',
            related_object_id=loan.id,
        )

        return redirect('client-credit-detail', pk=loan.id)


class ClientCreditDetailView(ClientRequiredMixin, DetailView):
    model = LoanApplication
    template_name = 'client/credits/detail.html'
    context_object_name = 'loan'

    def get_queryset(self):
        return LoanApplication.objects.filter(client=self.request.user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['active_tab'] = 'credits'
        ctx['schedule'] = RepaymentSchedule.objects.filter(loan=self.object)
        from datetime import date
        ctx['today'] = date.today()
        return ctx
