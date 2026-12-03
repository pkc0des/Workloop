from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("create/", views.create_project, name="create_project"),
    path("view_projects/", views.view_projects, name="view_projects")
]
