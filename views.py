from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from django.contrib import messages

from .models import Student
from .forms import StudentForm


# ==============================
# Student List
# ==============================
def student_list(request):

    q = request.GET.get('q', '').strip()

    students = Student.objects.all().order_by('-id')

    if q:
        students = students.filter(
            Q(name__icontains=q) |
            Q(email__icontains=q) |
            Q(mobile__icontains=q) |
            Q(course__icontains=q)
        )

    return render(
        request,
        'students/student_list.html',
        {
            'students': students,
            'search_query': q
        }
    )


# ==============================
# Add Student
# ONLY LIBRARIAN
# ==============================
def add_student(request):

    # Security check
    if not request.user.profile.role == "Librarian":
        messages.error(
            request,
            "Only Librarian can add students."
        )
        return redirect('student_list')

    if request.method == 'POST':

        form = StudentForm(request.POST)

        if form.is_valid():

            student = form.save()

            messages.success(
                request,
                f"Student {student.name} added successfully!"
            )

            return redirect('student_list')

    else:
        form = StudentForm()

    return render(
        request,
        'students/add_student.html',
        {
            'form': form,
            'page_title': 'Add Student'
        }
    )


# ==============================
# Edit Student
# ==============================
def edit_student(request, id):

    student = get_object_or_404(Student, id=id)

    # Only Librarian can edit
    if request.user.profile.role != "Librarian":
        messages.error(
            request,
            "Only Librarian can edit students."
        )
        return redirect('student_list')

    if request.method == 'POST':

        form = StudentForm(
            request.POST,
            instance=student
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                f"Student {student.name} updated successfully!"
            )

            return redirect('student_list')

    else:
        form = StudentForm(instance=student)

    return render(
        request,
        'students/add_student.html',
        {
            'form': form,
            'page_title': 'Edit Student'
        }
    )


# ==============================
# Delete Student
# ONLY LIBRARIAN
# ==============================
def delete_student(request, id):

    student = get_object_or_404(
        Student,
        id=id
    )

    if request.user.profile.role != "Librarian":
        messages.error(
            request,
            "Only Librarian can delete students."
        )
        return redirect('student_list')

    if request.method == 'POST':

        student_name = student.name

        student.delete()

        messages.success(
            request,
            f"Student {student_name} deleted successfully!"
        )

    return redirect('student_list')