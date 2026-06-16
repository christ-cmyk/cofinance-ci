from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect, render
from django.views import View
from django.views.generic import ListView
from django.contrib import messages
from datetime import date, timedelta
from apps.accounts.middleware import ClientRequiredMixin
from .models import InsuranceProduct, Subscription


class InsuranceCatalogView(ClientRequiredMixin, ListView):
    model = InsuranceProduct
    template_name = 'client/insurance/catalog.html'
    context_object_name = 'products'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['active_tab'] = 'insurance'
        return ctx


class SubscribeView(ClientRequiredMixin, View):
    def get(self, request):
        return redirect('insurance-catalog')

    def post(self, request):
        product_id = request.POST.get('product_id')
        product = InsuranceProduct.objects.get(id=product_id)
        start = date.today()
        end = start + timedelta(days=product.duration_days)
        Subscription.objects.create(
            client=request.user,
            product=product,
            start_date=start,
            end_date=end,
        )
        messages.success(request, f'Vous avez souscrit à {product.name}')
        return redirect('insurance-my-subscriptions')


class MySubscriptionsView(ClientRequiredMixin, ListView):
    model = Subscription
    template_name = 'client/insurance/my_subscriptions.html'
    context_object_name = 'subscriptions'

    def get_queryset(self):
        return Subscription.objects.filter(client=self.request.user).select_related('product')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['active_tab'] = 'insurance'
        return ctx
