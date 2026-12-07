
from django.urls import path
from . import views

urlpatterns = [

    # Books List
    path("", views.books_list, name="books"),

    # Add Book
    path("add/", views.add_book, name="add_book"),

    # Edit Book
    path("edit/<int:id>/", views.edit_book, name="edit_book"),

    # Delete Book
    path("delete/<int:id>/", views.delete_book, name="delete_book"),

    # REST API - Get All Books
    path("api/books/", views.BookListAPIView.as_view(), name="book-api"),

]
