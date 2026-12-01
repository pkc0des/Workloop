from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User

# Register your models here.

@admin.register(User)
class WorkloopUserAdmin(UserAdmin):
    fieldsets = (
        *(UserAdmin.fieldsets or ()),
        ("Workloop", {"fields": ("role",)}),
    )

    add_fieldsets = (
        *(UserAdmin.add_fieldsets or ()),
        ("Workloop", {"fields": ("role",)}),
    )
    
    list_display = ("username", "email", "role", "is_staff")
    list_filter = (*UserAdmin.list_filter,"role")


