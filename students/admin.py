from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html

from .models import Student


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):

    # =========================
    # TABLE COLUMNS
    # =========================

    list_display = (
        'student_id',
        'name',
        'email',
        'mobile',
        'course',
        'action_buttons',
    )


    # =========================
    # SEARCH
    # =========================

    search_fields = (
        'name',
        'email',
        'mobile',
        'course',
    )


    # =========================
    # ORDERING
    # 1, 2, 3, 4...
    # =========================

    ordering = (
        'id',
    )


    # =========================
    # PAGINATION
    # 10 STUDENTS PER PAGE
    # =========================

    list_per_page = 10


    # =========================
    # REMOVE "ADD STUDENT"
    # =========================

    def has_add_permission(self, request):
        return False


    # =========================
    # STUDENT ID
    # =========================

    @admin.display(
        description='ID',
        ordering='id'
    )
    def student_id(self, obj):
        return obj.id


    # =========================
    # EDIT + DELETE BUTTONS
    # =========================

    @admin.display(description='Action')
    def action_buttons(self, obj):

        edit_url = reverse(
            'admin:students_student_change',
            args=[obj.id]
        )

        delete_url = reverse(
            'admin:students_student_delete',
            args=[obj.id]
        )

        return format_html(
            '''
            <a href="{}"
               title="Edit"
               style="
                    color:#16a34a;
                    font-size:18px;
                    margin-right:16px;
                    text-decoration:none;
               ">
                ✏
            </a>

            <a href="{}"
               title="Delete"
               style="
                    color:#dc2626;
                    font-size:18px;
                    text-decoration:none;
               ">
                🗑
            </a>
            ''',
            edit_url,
            delete_url
        )