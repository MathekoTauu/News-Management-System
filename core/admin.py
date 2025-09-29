# core/admin.py
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser


class CustomUserAdmin(UserAdmin):
    model = CustomUser
    list_display = ['username', 'email', 'role', 'is_staff']
    list_filter = ['role', 'is_staff', 'is_superuser']
    fieldsets = UserAdmin.fieldsets + (
        ('Role Information', {'fields': ('role',)}),
        ('Subscriptions', {'fields': ('subscribed_publishers', 'subscribed_journalists')}),
    )
    filter_horizontal = ('subscribed_publishers', 'subscribed_journalists')

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        # Editors see all users, journalists see only themselves, readers see only themselves
        if request.user.role == 'editor':
            return qs
        return qs.filter(pk=request.user.pk)

    def has_change_permission(self, request, obj=None):
        # Editors can change any user, others only themselves
        if request.user.role == 'editor':
            return True
        if obj is not None:
            return obj == request.user
        return True

admin.site.register(CustomUser, CustomUserAdmin)