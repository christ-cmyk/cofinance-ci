from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView
from apps.accounts.middleware import ClientRequiredMixin, AgentRequiredMixin
from .models import Conversation


class ClientChatRoomView(ClientRequiredMixin, TemplateView):
    template_name = 'client/chat/room.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['active_tab'] = 'chat'
        ctx['conversations'] = Conversation.objects.filter(
            client=self.request.user
        ).order_by('-updated_at')
        return ctx


class ClientChatDetailView(ClientRequiredMixin, TemplateView):
    template_name = 'client/chat/room.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['active_tab'] = 'chat'
        ctx['active_conv_id'] = int(self.kwargs['pk'])
        ctx['conversations'] = Conversation.objects.filter(
            client=self.request.user
        ).order_by('-updated_at')
        return ctx


class AgentChatRoomView(AgentRequiredMixin, TemplateView):
    template_name = 'client/chat/room.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['active_tab'] = 'chat'
        ctx['conversations'] = Conversation.objects.filter(
            agent=self.request.user
        ) | Conversation.objects.filter(status='OPEN', agent__isnull=True)
        ctx['conversations'] = ctx['conversations'].order_by('-updated_at').distinct()
        return ctx
