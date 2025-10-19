from django.shortcuts import render

def about(request):
    return render(request, "pages/about.html")

def help_view(request):
    return render(request, "pages/help.html")
