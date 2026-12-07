from django.urls import path
from . import views


urlpatterns = [
    path(
        '',
        views.fine_list,
        name='fine_list'
    ),

    path(
        'delete/<int:id>/',
        views.delete_fine,
        name='delete_fine'
    ),
]