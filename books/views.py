
from django.shortcuts import render, redirect, get_object_or_404
from .models import Book
from .forms import BookForm

# REST API imports
from rest_framework import generics
from .serializers import BookSerializer


# Books List + Default Data + Search
def books_list(request):

    # Default Books (ફક્ત પહેલી વખત જ add થશે)
    if Book.objects.count() == 0:

        Book.objects.create(
            title="Python Programming",
            author="Guido van Rossum",
            category="Programming",
            quantity=20
        )

        Book.objects.create(
            title="Java Programming",
            author="Herbert Schildt",
            category="Programming",
            quantity=15
        )

        Book.objects.create(
            title="Database Management",
            author="Korth",
            category="Database",
            quantity=12
        )

        Book.objects.create(
            title="Computer Networks",
            author="Andrew Tanenbaum",
            category="Networking",
            quantity=18
        )

        Book.objects.create(
            title="Operating System",
            author="Galvin",
            category="OS",
            quantity=10
        )

    q = request.GET.get("q")

    if q:
        books = Book.objects.filter(title__icontains=q)
    else:
        books = Book.objects.all()

    return render(request, "books/books_list.html", {
        "books": books
    })


# Add Book
def add_book(request):

    if request.method == "POST":

        form = BookForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect("books")

    else:
        form = BookForm()

    return render(request, "books/add_book.html", {"form": form})


# Edit Book
def edit_book(request, id):

    book = get_object_or_404(Book, id=id)

    if request.method == "POST":

        form = BookForm(request.POST, instance=book)

        if form.is_valid():
            form.save()
            return redirect("books")

    else:
        form = BookForm(instance=book)

    return render(request, "books/edit_book.html", {"form": form})


# Delete Book
def delete_book(request, id):

    book = get_object_or_404(Book, id=id)
    book.delete()

    return redirect("books")


# REST API - Get All Books
class BookListAPIView(generics.ListAPIView):

    queryset = Book.objects.all()
    serializer_class = BookSerializer
