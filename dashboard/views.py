import json
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponseRedirect, JsonResponse
from django.urls import reverse

from accounts.models import User
from .models import Project
from .forms import ProjectForm, MessageForm
from .utils import get_num_active_projects, get_num_unique_clients, get_yearly_revenue, get_role

# Create your views here.
@login_required
def dashboard(request):
    user = request.user

    num_active_projects = get_num_active_projects(user)
    num_clients = get_num_unique_clients(user)
    yearly_revenue = get_yearly_revenue(user)

    return render(request, "dashboard/dashboard.html", {
        "project_count": num_active_projects,
        "client_count": num_clients,
        "ytd_revenue": yearly_revenue,
        "role": get_role(user)
    })

@login_required
def create_project(request):
    user = request.user
    role = get_role(user)

    if role == "client":
        return redirect("view_projects")

    if request.method == "POST":
       

        form = ProjectForm(request.POST)
        if form.is_valid():
            project = form.save(commit=False)
            project.owner = request.user

            project.save()
            return redirect("view_projects")
        else:
            return render(request, "dashboard/create_project.html", {
                "form": form,
            })

    return render(request, "dashboard/create_project.html", {
        "form": ProjectForm(),
    })

@login_required
def view_projects(request):
    projects = Project.objects.filter(owner=request.user)

    return render(request, "dashboard/view_projects.html", {
        "projects": projects,
        "role": get_role(request.user)
    })

@login_required
def view_project(request, project_id):
    project = get_object_or_404(Project, pk=project_id, owner=request.user)
    role = get_role(request.user)

    # Must be called project_messages so it doesn't conflict with Django's built in 'messages'
    project_messages = project.messages.all() #type: ignore

    return render(request, "dashboard/view_project.html", {
        "project": project,
        "project_messages": project_messages,
        "role": role,
    })

@login_required
def connect_client(request):
    if request.method == "POST":
        data = json.loads(request.body)
        client_email = data.get('client_email')
        project_id = data.get('project_id')

        project = get_object_or_404(Project, pk=project_id, owner=request.user)
        if project.client_id is not None: #type: ignore
            return JsonResponse({"error": "This project already has a client"}, status=400)

        client = User.objects.filter(email=client_email, role=User.Role.CLIENT).first()
        if client is None:
            return JsonResponse({"error": "No client account uses that email."}, status=404)
    
        project.client = client
        project.save()
        return JsonResponse({"message": "Successfully connected client."})

    return JsonResponse({"error": "Request method must be POST."}, status=405)

@login_required
def send_message(request):

    if request.method != "POST":
        return JsonResponse({"error": "POST method required!"}, status=400)

    data = json.loads(request.body)
    project_id = data.get('project_id')
    
    project = get_object_or_404(Project, pk=project_id, owner=request.user)
    form = MessageForm(data)

    if form.is_valid():
        message = form.save(commit=False)
        message.sender = request.user
        message.project = project
        message.save()

        return JsonResponse({"message": "Successfully sent message!", "sender": request.user.username}, status=200)
    else:
        return JsonResponse({"error": "Invalid message!"}, status=400)

@login_required
def settings_view(request):
    role = get_role(request.user)
    return render(request, "dashboard/settings.html", {
        "role": role
    })

