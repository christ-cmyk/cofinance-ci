from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect
from django.views import View
from django.views.generic import ListView
from apps.accounts.middleware import ClientRequiredMixin
from .models import Notification


class NotificationListWebView(ClientRequiredMixin, ListView):
    model = Notification
    template_name = 'client/notifications/list.html'
    context_object_name = 'notifications'

    def get_queryset(self):
        return Notification.objects.filter(recipient=self.request.user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['active_tab'] = 'notifications'
        return ctx


class MarkNotificationAsReadWebView(ClientRequiredMixin, View):
    def post(self, request, pk):
        notif = get_object_or_404(Notification, pk=pk, recipient=request.user)
        notif.is_read = True
        notif.save(update_fields=['is_read'])
        return redirect('client-notifications')


class MarkAllNotificationsAsReadWebView(ClientRequiredMixin, View):
    def post(self, request):
        Notification.objects.filter(recipient=request.user, is_read=False).update(is_read=True)
        return redirect('client-notifications')
