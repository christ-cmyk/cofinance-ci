from django.views.generic import ListView
from django.contrib.auth import get_user_model
from apps.accounts.middleware import AdminRequiredMixin
from .models import LoanApplication

User = get_user_model()


class AdminCreditListView(AdminRequiredMixin, ListView):
    model = LoanApplication
    template_name = 'admin_panel/credits/list.html'
    context_object_name = 'loans'

    def get_queryset(self):
        qs = LoanApplication.objects.all().select_related('client', 'agent')
        status = self.request.GET.get('status')
        if status:
            qs = qs.filter(status=status)
        agent = self.request.GET.get('agent')
        if agent:
            qs = qs.filter(agent_id=agent)
        region = self.request.GET.get('region')
        if region:
            qs = qs.filter(client__region__icontains=region)
        from_date = self.request.GET.get('from_date')
        if from_date:
            qs = qs.filter(submitted_at__date__gte=from_date)
        to_date = self.request.GET.get('to_date')
        if to_date:
            qs = qs.filter(submitted_at__date__lte=to_date)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['active_tab'] = 'loans'
        ctx['current_filter'] = self.request.GET.get('status', '')
        ctx['agents'] = User.objects.filter(role='AGENT').order_by('username')
        ctx['regions'] = [
            'Abidjan', 'Bas-Sassandra', 'Comoé', 'Denguélé', 'Gôh-Djiboua',
            'Lacs', 'Lagunes', 'Montagnes', 'Sassandra-Marahoué', 'Savanes',
            'Vallée du Bandama', 'Woroba', 'Yamoussoukro', 'Zanzan',
        ]
        ctx['filters'] = {
            'agent': self.request.GET.get('agent', ''),
            'region': self.request.GET.get('region', ''),
            'from_date': self.request.GET.get('from_date', ''),
            'to_date': self.request.GET.get('to_date', ''),
        }
        return ctx
