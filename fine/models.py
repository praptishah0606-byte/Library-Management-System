
from django.db import models
from students.models import Student
from books.models import Book
from transactions.models import Transaction


class Fine(models.Model):

    PAYMENT_STATUS = [
        ("Paid", "Paid"),
        ("Unpaid", "Unpaid"),
    ]

    # Each fine belongs to one specific transaction.
    transaction = models.OneToOneField(
        Transaction,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="fine_record"
    )

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name="fines"
    )

    book = models.ForeignKey(
        Book,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="fines"
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    payment_status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS,
        default="Unpaid"
    )

    paid_at = models.DateTimeField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.student.name} - ₹{self.amount} - {self.payment_status}"
