from django.contrib import admin
from .models import Book


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'title',
        'author',
        'category',
        'quantity',
    )

    search_fields = (
        'title',
        'author',
        'category',
    )

    list_filter = (
        'category',
    )

    # ID 1, 2, 3, 4 ... 10
    ordering = ('id',)

    list_per_page = 10