from django.contrib import admin
from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['id', 'schedule', 'amount_paid', 'payment_method', 'paid_at', 'penalty']
    list_filter = ['payment_method']
