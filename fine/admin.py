from django.contrib import admin
from .models import Fine


@admin.register(Fine)
class FineAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "student",
        "book",
        "amount",
        "payment_status",
        "paid_at",
        "created_at",
    )

    list_filter = (
        "payment_status",
        "created_at",
    )

    search_fields = (
        "student__name",
        "book__title",
    )

    ordering = ("-id",)