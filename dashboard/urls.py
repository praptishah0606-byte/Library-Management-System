
from django.urls import path
from . import views

urlpatterns = [
    
    path('', views.dashboard, name='dashboard'),

    path('student/', views.student_dashboard, name='student_dashboard'),

    path('librarian/', views.librarian_dashboard, name='librarian_dashboard'),

    
    path('settings/', views.settings, name='settings'),

   
    path('logout/', views.logout_view, name='logout'),
]

