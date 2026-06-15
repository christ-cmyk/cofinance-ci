from django.contrib import admin
from .models import LoanApplication, RepaymentSchedule


@admin.register(LoanApplication)
class LoanApplicationAdmin(admin.ModelAdmin):
    list_display = ['id', 'client', 'amount', 'status', 'eligibility_score', 'submitted_at']
    list_filter = ['status']
    search_fields = ['client__username', 'client__email']


@admin.register(RepaymentSchedule)
class RepaymentScheduleAdmin(admin.ModelAdmin):
    list_display = ['loan', 'installment_number', 'due_date', 'amount_due', 'is_paid']
    list_filter = ['is_paid']
