from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Student

@admin.register(Student)
class StudentAdmin(UserAdmin):
    model = Student
    list_display  = ("student_id", "full_name", "email", "branch", "current_year", "is_verified", "is_staff")
    search_fields = ("student_id", "full_name", "email")
    ordering      = ("date_joined",)

    fieldsets = (
        ("Login Info",    {"fields": ("student_id", "password")}),
        ("Personal Info", {"fields": ("full_name", "email", "phone", "profile_picture", "bio", "branch", "current_year")}),
        ("Permissions",   {"fields": ("is_active", "is_staff", "is_superuser", "is_verified")}),
    )
    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("student_id", "email", "full_name", "password1", "password2"),
        }),
    )
