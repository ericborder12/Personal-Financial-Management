from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    ordering = ("email",)
    list_display = (
        "email",
        "display_name",
        "is_staff",
        "is_active",
        "is_admin_locked",
    )
    list_filter = ("is_active", "is_admin_locked", "is_staff")
    search_fields = ("email", "display_name")
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Thông tin", {"fields": ("display_name",)}),
        (
            "Quyền và trạng thái",
            {
                "fields": (
                    "is_active",
                    "is_admin_locked",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                )
            },
        ),
        ("Ngày", {"fields": ("last_login", "date_joined")}),
    )
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": ("email", "display_name", "password1", "password2"),
            },
        ),
    )

    def save_model(self, request, obj, form, change):
        if change:
            previous = User.objects.only("is_active", "is_admin_locked").get(
                pk=obj.pk
            )
            if previous.is_active and not obj.is_active:
                obj.is_admin_locked = True
        if obj.is_admin_locked:
            obj.is_active = False
        super().save_model(request, obj, form, change)
