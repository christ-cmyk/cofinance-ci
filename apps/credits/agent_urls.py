from django.urls import path
from .agent_views import AgentLoanListView, AgentLoanDetailView, AgentLoanUpdateStatusView

urlpatterns = [
    path('', AgentLoanListView.as_view(), name='agent-loan-list'),
    path('<int:pk>/', AgentLoanDetailView.as_view(), name='agent-loan-detail'),
    path('<int:pk>/update-status/', AgentLoanUpdateStatusView.as_view(), name='agent-loan-update-status'),
]
