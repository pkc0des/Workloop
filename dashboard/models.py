from django.db import models
from django.conf import settings

# Create your models here.

class Project(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        REVIEW = "review", "Review"
        DONE = "done", "Done"

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="projects")
    name = models.CharField(max_length=64)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE
    )
    due_date = models.DateField(blank=True, null=True)
    charge = models.DecimalField(
        max_digits=8,
        decimal_places=2
    )
    client_name = models.CharField(max_length=64)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


    def __str__(self) -> str:
        return f"{self.name} owned by {self.owner}"




