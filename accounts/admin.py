from django.contrib import admin

from .models import User


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ("email", "last_name", "first_name", "role", "is_active", "created_at", "last_login")
    list_filter = ("role", "is_active", "language")
    search_fields = ("email", "last_name", "first_name")
    exclude = ("password", "last_login")
