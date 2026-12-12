from django.utils import timezone
from django.db.models import Sum, Count, Q

from .models import Project, Message
from accounts.models import User

def get_num_active_projects(user, freelancer):
    if freelancer:
        return Project.objects.filter(owner=user, status=Project.Status.ACTIVE).count()
    return Project.objects.filter(client=user, status=Project.Status.ACTIVE).count()

def get_num_unique_clients(user, freelancer):
    if freelancer:
        return Project.objects.filter(owner=user).aggregate(total=Count("client", distinct=True))["total"]
    return Project.objects.filter(client=user).aggregate(total=Count("owner", distinct=True))["total"]
   
def get_yearly_revenue(user, freelancer):
    if freelancer:
        return Project.objects.filter(owner=user, created_at__year=timezone.now().year).aggregate(total=Sum("charge", default=0))["total"]
    return Project.objects.filter(client=user, created_at__year=timezone.now().year).aggregate(total=Sum("charge", default=0))["total"]

def mark_messages_read(user, project):
    project.messages.exclude(sender=user).filter(is_read=False).update(is_read=True)
   

def get_num_unread_messages(user):
    return (
        Message.objects
        .filter(Q(project__owner=user) | Q(project__client=user), is_read=False)
        .exclude(sender=user)
        .count()
    )

def get_role(user):
    return User.Role(user.role)

def get_status(project):
    return Project.Status(project.status)
