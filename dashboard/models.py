from django.db import models
from workloop.settings import AUTH_USER_MODEL

# Create your models here.

class Project(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        REVIEW = "review", "Review"
        DONE = "done", "Done"

    owner = models.ForeignKey(AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="projects")
    project_name = models.CharField(max_length=64)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default = Status.ACTIVE
    )
    due_date = models.DateField(null=True)
    charge = models.DecimalField(
        max_digits=8,
        decimal_places=2
    )
    client_name = models.CharField(max_length=64)




