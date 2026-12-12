from django.contrib import admin

from .models import ContactMessage


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("nom", "telephone", "created_at", "is_read")
    list_filter = ("is_read", "created_at")
    search_fields = ("nom", "telephone", "message")
    list_editable = ("is_read",)
    readonly_fields = ("nom", "telephone", "message", "created_at")
