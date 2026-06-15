from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['username', 'email', 'role', 'phone', 'region', 'is_active']
    list_filter = ['role', 'is_active', 'region']
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Profil', {'fields': ('role', 'phone', 'region', 'avatar')}),
    )
