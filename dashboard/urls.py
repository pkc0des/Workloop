from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("create/", views.create_project, name="create_project"),
    path("view_projects/", views.view_projects, name="view_projects"),
    path("projects/<int:project_id>/", views.view_project, name="view_project"),
    path("projects/connect_client", views.connect_client, name="connect_client"),
    path("projects/send_message", views.send_message, name="send_message"),
    path("projects/submit_review", views.submit_review, name="submit_review"),
    path("projects/approve", views.approve_version, name="approve_review"),
    path("settings", views.settings_view, name="settings")
]
