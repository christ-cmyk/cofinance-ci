from django.urls import path
from .views import RecordPaymentView, ClientPaymentHistoryView, RepaymentScheduleView

urlpatterns = [
    path('pay/', RecordPaymentView.as_view(), name='repayment-pay'),
    path('history/', ClientPaymentHistoryView.as_view(), name='repayment-history'),
    path('schedule/', RepaymentScheduleView.as_view(), name='repayment-schedule'),
]
