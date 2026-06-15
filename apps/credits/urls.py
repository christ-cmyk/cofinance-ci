from django.urls import path
from .views import (
    LoanApplicationCreateView,
    MyLoanListView,
    LoanApplicationDetailView,
    LoanApplicationUpdateStatusView,
    LoanListAdminView,
)

urlpatterns = [
    path('apply/', LoanApplicationCreateView.as_view(), name='credit-apply'),
    path('my-loans/', MyLoanListView.as_view(), name='credit-my-loans'),
    path('<int:pk>/', LoanApplicationDetailView.as_view(), name='credit-detail'),
    path('<int:pk>/update-status/', LoanApplicationUpdateStatusView.as_view(), name='credit-update-status'),
    path('', LoanListAdminView.as_view(), name='credit-list-admin'),
]
