
from django.shortcuts import render, redirect
from django.contrib.auth import logout


# ==================================================
# ADMIN DASHBOARD
# ==================================================

def dashboard(request):
    return render(
        request,
        "dashboard/dashboard.html"
    )


# ==================================================
# FACULTY DASHBOARD
# ==================================================

def faculty_dashboard(request):
    return render(
        request,
        "dashboard/faculty_dashboard.html"
    )


# ==================================================
# STUDENT DASHBOARD
# ==================================================

def student_dashboard(request):
    return render(
        request,
        "dashboard/student_dashboard.html"
    )


# ==================================================
# LIBRARIAN DASHBOARD
# ==================================================

def librarian_dashboard(request):
    return render(
        request,
        "dashboard/librarian.html"
    )


# ==================================================
# BOOKS
# ==================================================

def books(request):
    return render(
        request,
        "dashboard/books.html"
    )


# ==================================================
# STUDENTS
# ==================================================

def students(request):
    return render(
        request,
        "dashboard/students.html"
    )


# ==================================================
# ISSUE BOOK
# ==================================================

def issue_book(request):
    return render(
        request,
        "dashboard/issue_book.html"
    )


# ==================================================
# REPORTS
# ==================================================

def reports(request):
    return render(
        request,
        "dashboard/reports.html"
    )


# ==================================================
# SETTINGS
# ==================================================

def settings(request):
    return render(
        request,
        "dashboard/settings.html"
    )


# ==================================================
# LOGOUT
# ==================================================

def logout_view(request):
    logout(request)
    return redirect("login")

