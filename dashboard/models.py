from django.db import models
from django.conf import settings

# Create your models here.

class Project(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        REVIEW = "review", "Review"
        DONE = "done", "Done"

    class Color(models.TextChoices):
        SLATE = "slate", "Slate"
        VIOLET = "violet", "Violet"
        TEAL = "teal", "Teal"
        ROSE = "rose", "Rose"
        CORAL = "coral", "Coral"
        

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
    client = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="client_projects", null=True, limit_choices_to={"role": "client"})
    created_at = models.DateTimeField(auto_now_add=True)
    color = models.CharField(
        max_length=20,
        choices=Color.choices,
        default=Color.SLATE
    )

    class Meta:
        ordering = ["-created_at"]


    def __str__(self) -> str:
        return f"{self.name} owned by {self.owner}"


class Message(models.Model):
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="sent_messages")
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="messages")
    content = models.TextField()
    image = models.ImageField(upload_to="messages/", blank=True, null=True)
    is_read = models.BooleanField(blank=True, default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.sender} sent a message in {self.project}"


