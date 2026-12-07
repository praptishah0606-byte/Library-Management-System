
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.utils import timezone
from django.db import transaction as db_transaction

from decimal import Decimal, InvalidOperation
from datetime import datetime, timedelta

from .models import Transaction
from students.models import Student
from books.models import Book
from fine.models import Fine

import qrcode
import base64
from io import BytesIO


# ============================================================
# FINE SETTINGS
# ============================================================

FINE_PER_DAY = Decimal("10.00")


# ============================================================
# ISSUE BOOK
# ============================================================

def transaction_list(request):

    transactions = (
        Transaction.objects
        .select_related("student", "book")
        .order_by("-id")
    )

    students = Student.objects.all().order_by("name")

    books = (
        Book.objects
        .filter(quantity__gt=0)
        .order_by("title")
    )

    if request.method == "POST":

        student_id = request.POST.get("student")
        book_ids = request.POST.getlist("books")
        issue_date = request.POST.get("issue_date")

        if not student_id:
            messages.error(request, "Please select a student.")
            return redirect("transaction_list")

        if not book_ids:
            messages.error(request, "Please select at least one book.")
            return redirect("transaction_list")

        if not issue_date:
            messages.error(request, "Please select Issue Date.")
            return redirect("transaction_list")

        try:
            issue_date_obj = datetime.strptime(
                issue_date, "%Y-%m-%d"
            ).date()
        except ValueError:
            messages.error(request, "Invalid Issue Date.")
            return redirect("transaction_list")

        student = get_object_or_404(Student, id=student_id)

        due_date = issue_date_obj + timedelta(days=7)

        book_ids = list(dict.fromkeys(book_ids))

        issued_count = 0
        unavailable_books = []

        try:
            with db_transaction.atomic():

                for book_id in book_ids:

                    book = (
                        Book.objects
                        .select_for_update()
                        .filter(id=book_id)
                        .first()
                    )

                    if not book:
                        continue

                    if book.quantity <= 0:
                        unavailable_books.append(book.title)
                        continue

                    Transaction.objects.create(
                        student=student,
                        book=book,
                        issue_date=issue_date_obj,
                        due_date=due_date,
                        return_date=None,
                        status="Issued",
                        fine_amount=Decimal("0.00"),
                        fine_paid=False,
                    )

                    book.quantity -= 1
                    book.save(update_fields=["quantity"])

                    issued_count += 1

        except Exception as e:
            messages.error(
                request,
                f"Error while issuing book: {str(e)}"
            )
            return redirect("transaction_list")

        if issued_count:
            messages.success(
                request,
                f"{issued_count} book(s) issued successfully. "
                f"Due Date: {due_date.strftime('%d-%m-%Y')}"
            )

        if unavailable_books:
            messages.warning(
                request,
                "These books are not available: "
                + ", ".join(unavailable_books)
            )

        return redirect("transaction_list")

    context = {
        "transactions": transactions,
        "students": students,
        "books": books,
    }

    return render(
        request,
        "transactions/issue_book.html",
        context
    )


# ============================================================
# RETURN BOOK
# ============================================================

def return_book(request):

    today = timezone.localdate()

    students = Student.objects.all().order_by("name")

    selected_student = None

    student_id = (
        request.POST.get("student")
        or request.GET.get("student")
    )

    if student_id:
        selected_student = Student.objects.filter(
            id=student_id
        ).first()

    books = list(Book.objects.all().order_by("title"))

    book_ids = [book.id for book in books]

    active_transactions = []

    if selected_student and book_ids:
        active_transactions = list(
            Transaction.objects.filter(
                student=selected_student,
                book_id__in=book_ids,
                status="Issued"
            )
            .select_related("student", "book")
            .order_by("-id")
        )

    transaction_by_book = {}

    for trans in active_transactions:
        if trans.book_id not in transaction_by_book:
            transaction_by_book[trans.book_id] = trans

    return_book_data = []

    for book in books:
        trans = transaction_by_book.get(book.id)

        return_book_data.append({
            "book": book,
            "transaction": trans,
            "is_issued": trans is not None,
            "available": book.quantity,
        })

    if request.method == "POST":

        student_id = request.POST.get("student")
        selected_book_ids = request.POST.getlist("books")

        if not student_id:
            messages.error(request, "Please select a student.")
            return redirect("return_book")

        selected_student = Student.objects.filter(
            id=student_id
        ).first()

        if not selected_student:
            messages.error(
                request,
                "Selected student was not found."
            )
            return redirect("return_book")

        if not selected_book_ids:
            messages.error(
                request,
                "Please select at least one issued book."
            )
            return redirect("return_book")

        selected_book_ids = list(dict.fromkeys(selected_book_ids))

        returned_count = 0
        total_fine = Decimal("0.00")
        returned_books = []

        try:
            with db_transaction.atomic():

                for book_id in selected_book_ids:

                    issued_transaction = (
                        Transaction.objects
                        .select_for_update()
                        .select_related("book", "student")
                        .filter(
                            book_id=book_id,
                            student=selected_student,
                            status="Issued"
                        )
                        .order_by("-id")
                        .first()
                    )

                    if not issued_transaction:
                        continue

                    book = issued_transaction.book
                    actual_return_date = timezone.localdate()
                    due_date = issued_transaction.due_date

                    if due_date:
                        late_days = max(
                            (actual_return_date - due_date).days,
                            0
                        )
                    else:
                        late_days = 0

                    fine_amount = Decimal(late_days) * FINE_PER_DAY

                    issued_transaction.return_date = actual_return_date
                    issued_transaction.status = "Returned"
                    issued_transaction.fine_amount = fine_amount

                    issued_transaction.fine_paid = (
                        fine_amount == Decimal("0.00")
                    )

                    issued_transaction.save(
                        update_fields=[
                            "return_date",
                            "status",
                            "fine_amount",
                            "fine_paid",
                        ]
                    )

                    book.quantity += 1
                    book.save(update_fields=["quantity"])

                    if fine_amount > Decimal("0.00"):

                        Fine.objects.create(
                            student=selected_student,
                            book=book,
                            amount=fine_amount,
                            payment_status="Unpaid",
                            paid_at=None,
                        )

                    total_fine += fine_amount
                    returned_count += 1

                    returned_books.append({
                        "transaction_id": issued_transaction.id,
                        "book_id": book.id,
                        "title": book.title,
                        "issue_date": (
                            issued_transaction.issue_date.strftime("%d/%m/%Y")
                            if issued_transaction.issue_date else ""
                        ),
                        "due_date": (
                            issued_transaction.due_date.strftime("%d/%m/%Y")
                            if issued_transaction.due_date else ""
                        ),
                        "return_date": actual_return_date.strftime("%d/%m/%Y"),
                        "late_days": late_days,
                        "fine": f"{fine_amount:.2f}",
                    })

        except Exception as e:
            messages.error(
                request,
                f"Error while returning book: {str(e)}"
            )
            return redirect("return_book")

        if returned_count == 0:
            messages.error(
                request,
                "Selected book(s) are not currently issued "
                "to this student."
            )
            return redirect("return_book")

        qr_code = None

        if total_fine > Decimal("0.00"):

            # Replace with your actual UPI ID.
            upi_id = "YOUR-UPI-ID@upi"

            upi_link = (
                f"upi://pay?"
                f"pa={upi_id}"
                f"&pn=Library"
                f"&am={total_fine:.2f}"
                f"&cu=INR"
            )

            qr = qrcode.make(upi_link)
            buffer = BytesIO()
            qr.save(buffer, format="PNG")

            qr_code = base64.b64encode(
                buffer.getvalue()
            ).decode("utf-8")

        request.session["qr_code"] = qr_code
        request.session["qr_fine_amount"] = f"{total_fine:.2f}"
        request.session["returned_student_id"] = selected_student.id
        request.session["returned_books"] = returned_books
        request.session["return_success"] = True

        messages.success(
            request,
            f"{returned_count} book(s) returned successfully."
        )

        if total_fine > Decimal("0.00"):
            messages.warning(
                request,
                f"Total Fine: ₹{total_fine:.2f}"
            )
        else:
            messages.success(request, "No fine is applicable.")

        return redirect("return_book")

    qr_code = request.session.pop("qr_code", None)
    qr_fine_amount = request.session.pop("qr_fine_amount", "0.00")
    returned_student_id = request.session.pop(
        "returned_student_id", None
    )
    returned_books = request.session.pop("returned_books", [])
    return_success = request.session.pop("return_success", False)

    returned_student = None

    if returned_student_id:
        returned_student = Student.objects.filter(
            id=returned_student_id
        ).first()

    context = {
        "students": students,
        "return_student": selected_student,
        "return_book_data": return_book_data,
        "today": today,
        "fine_per_day": FINE_PER_DAY,
        "qr_code": qr_code,
        "qr_fine_amount": qr_fine_amount,
        "returned_student": returned_student,
        "returned_books": returned_books,
        "success": return_success,
    }

    return render(
        request,
        "transactions/return_book.html",
        context
    )


# ============================================================
# HISTORY
# ============================================================

def history(request):

    transactions = (
        Transaction.objects
        .select_related("student", "book")
        .order_by("-id")
    )

    return render(
        request,
        "transactions/history.html",
        {"transactions": transactions}
    )


# ============================================================
# FINE / PAYMENT
# ============================================================

def fine_payment(request):

    today = timezone.localdate()

    students = Student.objects.all().order_by("name")

    # Automatically create/update fines for overdue issued books.
    overdue_transactions = (
        Transaction.objects
        .filter(
            status="Issued",
            due_date__lt=today
        )
        .select_related("student", "book")
    )

    for trans in overdue_transactions:

        late_days = (today - trans.due_date).days
        amount = Decimal(late_days) * FINE_PER_DAY

        existing_fine = (
            Fine.objects
            .filter(
                student=trans.student,
                book=trans.book,
                payment_status="Unpaid",
            )
            .order_by("-id")
            .first()
        )

        if existing_fine:
            existing_fine.amount = amount
            existing_fine.save(update_fields=["amount"])

        else:
            already_paid = Fine.objects.filter(
                student=trans.student,
                book=trans.book,
                payment_status="Paid",
            ).exists()

            if not already_paid:
                Fine.objects.create(
                    student=trans.student,
                    book=trans.book,
                    amount=amount,
                    payment_status="Unpaid",
                    paid_at=None,
                )

        trans.fine_amount = amount
        trans.save(update_fields=["fine_amount"])

    # Process payment form.
    if request.method == "POST":

        fine_id = request.POST.get("fine_id")

        if fine_id:

            fine = get_object_or_404(
                Fine.objects.select_related("student", "book"),
                id=fine_id
            )

        else:
            # Support forms that send student and amount.
            student_id = request.POST.get("student")
            amount_input = request.POST.get("amount")

            if not student_id or not amount_input:
                messages.error(
                    request,
                    "Please select a student and enter the fine amount."
                )
                return redirect("fine_payment")

            try:
                amount = Decimal(amount_input)

                if not amount.is_finite() or amount <= 0:
                    raise ValueError

            except (InvalidOperation, ValueError):
                messages.error(
                    request,
                    "Please enter a valid positive fine amount."
                )
                return redirect("fine_payment")

            student = get_object_or_404(Student, id=student_id)

            fine = (
                Fine.objects
                .filter(
                    student=student,
                    amount=amount,
                    payment_status="Unpaid",
                )
                .order_by("-id")
                .first()
            )

            if not fine:
                messages.error(
                    request,
                    "No matching unpaid fine was found for this "
                    "student and amount."
                )
                return redirect("fine_payment")

        if fine.payment_status == "Paid":
            messages.warning(
                request,
                "This fine has already been paid."
            )
            return redirect("fine_payment")

        fine.payment_status = "Paid"
        fine.paid_at = timezone.now()

        fine.save(
            update_fields=["payment_status", "paid_at"]
        )

        related_transaction = (
            Transaction.objects
            .filter(
                student=fine.student,
                book=fine.book,
                status="Returned",
                fine_amount=fine.amount,
                fine_paid=False,
            )
            .order_by("-id")
            .first()
        )

        if related_transaction:
            related_transaction.fine_paid = True
            related_transaction.save(update_fields=["fine_paid"])

        messages.success(
            request,
            f"₹{fine.amount:.2f} payment recorded for "
            f"{fine.student.name}."
        )

        return redirect("fine_payment")

    # Get all fine records.
    fines = (
        Fine.objects
        .select_related("student", "book")
        .order_by("-id")
    )

    unpaid_fines = fines.filter(payment_status="Unpaid")
    paid_fines = fines.filter(payment_status="Paid")

    total_records = fines.count()
    unpaid_count = unpaid_fines.count()
    paid_count = paid_fines.count()

    total_fine_amount = sum(
        (fine.amount for fine in fines),
        Decimal("0.00")
    )

    total_unpaid = sum(
        (fine.amount for fine in unpaid_fines),
        Decimal("0.00")
    )

    total_paid = sum(
        (fine.amount for fine in paid_fines),
        Decimal("0.00")
    )

    # Student-wise fine summary.
    student_fine_data = {}

    for fine in fines:

        student_id = fine.student_id

        if student_id not in student_fine_data:
            student_fine_data[student_id] = {
                "student_id": student_id,
                "student_name": fine.student.name,
                "total": Decimal("0.00"),
                "paid": Decimal("0.00"),
                "unpaid": Decimal("0.00"),
                "records": 0,
            }

        row = student_fine_data[student_id]
        row["total"] += fine.amount
        row["records"] += 1

        if fine.payment_status == "Paid":
            row["paid"] += fine.amount
        else:
            row["unpaid"] += fine.amount

    # Book-wise fine summary.
    book_fine_data = {}

    for fine in fines:

        if fine.book:

            book_id = fine.book_id

            if book_id not in book_fine_data:
                book_fine_data[book_id] = {
                    "book_id": book_id,
                    "book_title": fine.book.title,
                    "total": Decimal("0.00"),
                    "paid": Decimal("0.00"),
                    "unpaid": Decimal("0.00"),
                    "records": 0,
                }

            row = book_fine_data[book_id]
            row["total"] += fine.amount
            row["records"] += 1

            if fine.payment_status == "Paid":
                row["paid"] += fine.amount
            else:
                row["unpaid"] += fine.amount

    # QR codes for unpaid fines.
    qr_codes = {}

    # Replace with your actual UPI ID.
    upi_id = "YOUR-UPI-ID@upi"

    for fine in unpaid_fines:

        upi_link = (
            f"upi://pay?"
            f"pa={upi_id}"
            f"&pn=Library"
            f"&am={fine.amount:.2f}"
            f"&cu=INR"
        )

        qr = qrcode.make(upi_link)
        buffer = BytesIO()
        qr.save(buffer, format="PNG")

        qr_codes[fine.id] = base64.b64encode(
            buffer.getvalue()
        ).decode("utf-8")

    context = {
        "students": students,
        "fines": fines,
        "unpaid_fines": unpaid_fines,
        "paid_fines": paid_fines,
        "total_records": total_records,
        "unpaid_count": unpaid_count,
        "paid_count": paid_count,
        "total_fine_amount": total_fine_amount,
        "total_unpaid": total_unpaid,
        "total_paid": total_paid,
        "student_fine_data": student_fine_data.values(),
        "book_fine_data": book_fine_data.values(),
        "qr_codes": qr_codes,
        "upi_id": upi_id,
    }

    return render(
        request,
        "transactions/fine_payment.html",
        context
    )


# ============================================================
# DELETE TRANSACTION
# ============================================================

def delete_transaction(request, id):

    transaction_obj = get_object_or_404(
        Transaction,
        id=id
    )

    transaction_obj.delete()

    messages.success(
        request,
        "Transaction deleted successfully."
    )

    return redirect("history")


# ============================================================
# DELETE FINE
# ============================================================

def delete_fine(request, id):

    fine = get_object_or_404(
        Fine,
        id=id
    )

    fine.delete()

    messages.success(
        request,
        "Fine deleted successfully."
    )

    return redirect("fine_payment")
