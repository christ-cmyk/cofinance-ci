from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView
from django.db.models import Sum
from django.utils import timezone
from apps.accounts.middleware import ClientRequiredMixin
from apps.credits.models import LoanApplication, RepaymentSchedule
from .models import Payment
from datetime import date, timedelta


class ClientRepaymentListView(ClientRequiredMixin, ListView):
    model = Payment
    template_name = 'client/repayments/list.html'
    context_object_name = 'payments'

    def get_queryset(self):
        return Payment.objects.filter(
            schedule__loan__client=self.request.user
        ).select_related('schedule__loan').order_by('-paid_at')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['active_tab'] = 'repayments'

        total_paid = Payment.objects.filter(
            schedule__loan__client=self.request.user
        ).aggregate(total=Sum('amount_paid'))['total'] or 0
        ctx['total_paid'] = total_paid

        next_due = RepaymentSchedule.objects.filter(
            loan__client=self.request.user,
            is_paid=False,
        ).order_by('due_date').first()
        ctx['next_due'] = next_due

        today = date.today()
        months = []
        data = []
        for i in range(6):
            m = today.month - i
            y = today.year
            while m <= 0:
                m += 12
                y -= 1
            month_start = date(y, m, 1)
            if m == 12:
                month_end = date(y + 1, 1, 1)
            else:
                month_end = date(y, m + 1, 1)
            total = Payment.objects.filter(
                schedule__loan__client=self.request.user,
                paid_at__year=y,
                paid_at__month=m,
            ).aggregate(total=Sum('amount_paid'))['total'] or 0
            months.append(month_start.strftime('%b %Y'))
            data.append(float(total))

        months.reverse()
        data.reverse()
        ctx['chart_labels'] = months
        ctx['chart_data'] = data
        return ctx
