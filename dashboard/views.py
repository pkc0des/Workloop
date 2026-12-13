import json
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.db import transaction
from django.db.models import Q

from accounts.models import User
from .models import Project, Message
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

def _load_json(request) -> dict | JsonResponse:
    """Parse a JSON object from the request body, or return a 400 response to send back."""
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Could not decode JSON."}, status=400)
    if not isinstance(data, dict):
        return JsonResponse({"error": "Expected a JSON object."}, status=400)
    return data

@login_required
def submit_review(request):
    """Freelancer sends an active project to their client for review, with an optional note."""
    if request.method != "POST":
        return JsonResponse({"error": "POST method is required for this route"}, status=405)

    data = _load_json(request)
    if isinstance(data, JsonResponse):
        return data

    project = Project.objects.filter(pk=data.get('project_id'), owner=request.user).first()
    if project is None:
        return JsonResponse({"error": "This project wasn't found."}, status=404)

    if project.client_id is None: #type: ignore
        return JsonResponse({"error": "Connect a client before submitting for review."}, status=400)

    if project.status != Project.Status.ACTIVE:
        return JsonResponse({"error": "Only active projects can be submitted for review."}, status=400)

    note = str(data.get('message') or "").strip()
    content = f"Submitted a new version for review.\n\n{note}" if note else "Submitted a new version for review."

    with transaction.atomic():
        project.status = Project.Status.REVIEW
        project.save()
        Message.objects.create(sender=request.user, project=project, content=content)

    return JsonResponse({"message": "Submitted for review."}, status=200)

@login_required
def approve_version(request):
    """Client answers a review: approve (optionally finishing the project) or request changes."""
    if request.method != "POST":
        return JsonResponse({"error": "POST method is required for this route"}, status=405)

    data = _load_json(request)
    if isinstance(data, JsonResponse):
        return data

    project = Project.objects.filter(pk=data.get('project_id'), client=request.user).first()
    if project is None:
        return JsonResponse({"error": "Could not retrieve the project."}, status=404)

    if project.status != Project.Status.REVIEW:
        return JsonResponse({"error": "This project isn't waiting for your review."}, status=400)

    decision = data.get('decision', 'approve')
    if decision not in ("approve", "changes"):
        return JsonResponse({"error": "Unknown review decision."}, status=400)

    note = str(data.get('message') or "").strip()

    if decision == "changes":
        if not note:
            return JsonResponse({"error": "Tell your freelancer what to change."}, status=400)
        new_status = Project.Status.ACTIVE
        content = f"Requested changes.\n\n{note}"
    elif data.get('completed') is True:
        new_status = Project.Status.DONE
        content = "Approved the final version and marked the project done."
    else:
        new_status = Project.Status.ACTIVE
        content = "Approved this version."

    if decision == "approve" and note:
        content = f"{content}\n\n{note}"

    # Status change and the thread message succeed or fail together
    with transaction.atomic():
        project.status = new_status
        project.save()
        Message.objects.create(sender=request.user, project=project, content=content)

    return JsonResponse({"message": "Review saved.", "status": new_status}, status=200)
