from django.shortcuts import render
from django.contrib.auth import authenticate, login
from django.http import HttpResponseRedirect
from django.urls import reverse

from .forms import RegisterForm

# Create your views here.
def register_view(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()

            login(request, user)
            return HttpResponseRedirect(reverse("index"))   
        else:
            return render(request, "accounts/register.html", {
                "form": form
            })

    return render(request, "accounts/register.html", {
        "form": RegisterForm()
    })


def login_view(request):
    return render(request, "accounts/login.html")


