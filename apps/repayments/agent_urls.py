from django.urls import path
from .agent_views import AgentPaymentRecordView

urlpatterns = [
    path('record/', AgentPaymentRecordView.as_view(), name='agent-payment-record'),
]
