import json
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.db.models import Q

from accounts.models import User
from .models import Project
from .forms import ProjectForm, MessageForm
from .utils import get_num_active_projects, get_num_unique_clients, get_yearly_revenue, get_role, mark_messages_read, get_num_unread_messages, get_status

# Create your views here.
@login_required
def dashboard(request):
    user = request.user
    role = get_role(user)

    is_freelancer = (role == User.Role.FREELANCER)

    num_active_projects = get_num_active_projects(user, is_freelancer)
    num_clients = get_num_unique_clients(user, is_freelancer)
    yearly_revenue = get_yearly_revenue(user, is_freelancer)
    num_unread_messages = get_num_unread_messages(user)

    return render(request, "dashboard/dashboard.html", {
        "project_count": num_active_projects,
        "client_count": num_clients,
        "ytd_revenue": yearly_revenue,
        "num_unread_messages": num_unread_messages,
        "role": role
    })

@login_required
def create_project(request):
    user = request.user
    role = get_role(user)

    if role == User.Role.CLIENT:
        return redirect("view_projects")

    if request.method == "POST":
        form = ProjectForm(request.POST)
        if form.is_valid():
            project = form.save(commit=False)
            project.owner = request.user
            project.save()
            return redirect("view_projects")
        return render(request, "dashboard/create_project.html", {
            "form": form,
        })
    
    return render(request, "dashboard/create_project.html", {
        "form": ProjectForm(),
    })

@login_required
def view_projects(request):
    role = get_role(request.user)

    if role == User.Role.CLIENT:
        projects = Project.objects.filter(client=request.user)
    else:
        projects = Project.objects.filter(owner=request.user)

    num_unread_messages = get_num_unread_messages(request.user)

    return render(request, "dashboard/view_projects.html", {
        "projects": projects,
        "role": role,
        "num_unread_messages": num_unread_messages
    })

@login_required
def view_project(request, project_id):
    user = request.user
    role = get_role(user)
    

    if role == User.Role.CLIENT:
        project = get_object_or_404(Project, pk=project_id, client=request.user)
    else:
        project = get_object_or_404(Project, pk=project_id, owner=request.user)
    

    # Must be called project_messages so it doesn't conflict with Django's built in 'messages'
    project_messages = list(project.messages.all() )#type: ignore
    mark_messages_read(user, project)
    num_unread_messages = get_num_unread_messages(user)
    status = get_status(project)
    
    return render(request, "dashboard/view_project.html", {
        "project": project,
        "project_messages": project_messages,
        "num_unread_messages": num_unread_messages,
        "role": role,
        "status": status
    })

@login_required
def connect_client(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({"error": "Couldn't decode the JSON."}, status=400)
        
        client_email = data.get('client_email')
        project_id = data.get('project_id')

        project = Project.objects.filter(pk=project_id, owner=request.user).first()
        if project is None: 
            return JsonResponse({"error": "This project wasn't found."}, status=404)
        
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
        return JsonResponse({"error": "POST method required!"}, status=405)


    project_id = request.POST.get('project_id')
    project = Project.objects.filter(Q(owner=request.user) | Q(client=request.user), pk=project_id).first()

    if project is None:
        return JsonResponse({"error": "This project wasn't found."}, status=404)

    form = MessageForm(request.POST, request.FILES)

    if form.is_valid():
        message = form.save(commit=False)
        message.sender = request.user
        message.project = project
        message.save()

        return JsonResponse({"message": "Successfully sent message!", "sender": request.user.username, "image_url": message.image.url if message.image else None}, status=200)
    else:
        return JsonResponse({"error": "Invalid message!"}, status=400)

@login_required
def settings_view(request):
    role = get_role(request.user)
    return render(request, "dashboard/settings.html", {
        "role": role
    })

@login_required
def approve_version(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST method is required for this route"}, status=405)

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Could not decode JSON."}, status=400)

    project_id = data.get('project_id')
    project = Project.objects.filter(pk=project_id, client=request.user).first()

    if not project:
        return JsonResponse({"error": "Could not retrieve the project."}, status=404)

    # if completed:
    #     project.status = Project.Status.DONE
    #     project.save()
    #     return JsonResponse({"message": "Successfully marked project as done."}, status=200)

    project.status = Project.Status.ACTIVE
    project.save()
    return JsonResponse({"message": "Successfully validated update."}, status=200)
