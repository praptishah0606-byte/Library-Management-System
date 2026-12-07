from django.urls import path
from . import views

urlpatterns = [
    path('', views.settings_page, name='settings'),
    path('profile/', views.profile_page, name='profile'),
    path('change-password/', views.change_password_page, name='change_password'),
    path('theme/', views.theme_page, name='theme'),
    path('about/', views.about_page, name='about'),
]