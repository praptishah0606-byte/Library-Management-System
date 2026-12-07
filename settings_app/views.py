from django.shortcuts import render

def settings_page(request):
    return render(request, "settings_app/settings.html")

def profile_page(request):
    return render(request, "settings_app/profile.html")

def change_password_page(request):
    return render(request, "settings_app/change_password.html")

def theme_page(request):
    return render(request, "settings_app/theme.html")

def about_page(request):
    return render(request, "settings_app/about.html")