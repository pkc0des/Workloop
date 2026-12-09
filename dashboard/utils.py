from datetime import timedelta
from django.utils import timezone
from django.db.models import Sum, Count

from .models import Project, Message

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

def get_one_year_ago():
    return timezone.now() - timedelta(days=365)

def get_role(user):
    return (user.role).lower()
