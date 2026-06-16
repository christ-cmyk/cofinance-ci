from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect


class ClientRequiredMixin(LoginRequiredMixin):
    login_url = '/login/'

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect(self.login_url)
        if request.user.role != 'CLIENT':
            return redirect(self.login_url)
        return super().dispatch(request, *args, **kwargs)


class AgentRequiredMixin(LoginRequiredMixin):
    login_url = '/login/'

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect(self.login_url)
        if request.user.role not in ('AGENT', 'ADMIN'):
            return redirect(self.login_url)
        return super().dispatch(request, *args, **kwargs)


class AdminRequiredMixin(LoginRequiredMixin):
    login_url = '/login/'

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect(self.login_url)
        if request.user.role != 'ADMIN':
            return redirect(self.login_url)
        return super().dispatch(request, *args, **kwargs)
