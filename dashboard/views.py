from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect

from .forms import ProjectForm, MessageForm

# Create your views here.
@login_required
def dashboard(request):
    return render(request, "dashboard/dashboard.html")

@login_required
def create_project(request):
    if request.method == "POST":
        form = ProjectForm(request.POST)
        if form.is_valid():
            project = form.save(commit=False)
            project.owner = request.user
            project.save()
            redirect("dashboard")
        else:
            return render(request, "dashboard/create_project.html", {
                "form": form
            })

    return render(request, "dashboard/create_project.html", {
        "form": ProjectForm()
    })

