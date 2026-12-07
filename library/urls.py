from django.contrib import admin
from django.urls import path, include


urlpatterns = [

    # Admin
    path(
        "admin/",
        admin.site.urls
    ),

    # Accounts / Login
    path(
        "",
        include("accounts.urls")
    ),

    # Dashboard
    path(
        "dashboard/",
        include("dashboard.urls")
    ),

    # Books
    path(
        "books/",
        include("books.urls")
    ),

    # Students
    path(
        "students/",
        include("students.urls")
    ),

    # Transactions
    path(
        "transactions/",
        include("transactions.urls")
    ),

    # Reports
    path(
        "reports/",
        include("reports.urls")
    ),

    # Settings
    path(
        "settings/",
        include("settings_app.urls")
    ),
]