from django.shortcuts import render
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.http import HttpResponseRedirect
from django.urls import reverse

from .forms import RegisterForm
from .models import User

# Create your views here.
def register_view(request):
    # One form per role card; different auto_id so the two cards don't share input ids
    freelancer_form = RegisterForm(auto_id="freelancer_%s")
    client_form = RegisterForm(auto_id="client_%s")

    if request.method == "POST":
        role = request.POST.get("role")
        if role not in User.Role.values:
            role = User.Role.FREELANCER

        form = RegisterForm(request.POST, auto_id=f"{role}_%s")
        form.instance.role = role

        if form.is_valid():
            user = form.save()

            login(request, user)
            return HttpResponseRedirect(reverse("index"))

        # Put the bound form (with its errors) back in its own card
        if role == User.Role.CLIENT:
            client_form = form
        else:
            freelancer_form = form

    return render(request, "accounts/register.html", {
        "freelancer_form": freelancer_form,
        "client_form": client_form,
    })


def login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)

            return HttpResponseRedirect(reverse("index")) 
        else:
            return render(request, "accounts/login.html", {
                "form": form
            })

    return render(request, "accounts/login.html", {
        "form": AuthenticationForm()
    })

def logout_view(request):
    if request.method == "POST":
        logout(request)
        
    return HttpResponseRedirect(reverse("login"))
