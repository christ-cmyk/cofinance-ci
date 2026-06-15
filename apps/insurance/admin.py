from django.contrib import admin
from .models import InsuranceProduct, Subscription


@admin.register(InsuranceProduct)
class InsuranceProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'premium', 'coverage_type', 'duration_days']


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ['client', 'product', 'start_date', 'end_date', 'is_active']
    list_filter = ['is_active']
