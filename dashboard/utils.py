from datetime import timedelta
from django.utils import timezone
from django.db.models import Sum, Count

from .models import Project, Message

def get_num_active_projects(user):
    return Project.objects.filter(owner=user, status=Project.Status.ACTIVE).count()

def get_num_unique_clients(user):
    return Project.objects.filter(owner=user).aggregate(total=Count("client_name", distinct=True))["total"]

def get_yearly_revenue(user):
    return Project.objects.filter(owner=user, created_at__gte=get_one_year_ago()).aggregate(total=Sum("charge"))["total"]

def get_one_year_ago():
    return timezone.now() - timedelta(days=365)

def get_role(user):
    return (user.role).lower()
