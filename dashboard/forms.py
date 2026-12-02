from django.forms import ModelForm, DateInput

from .models import Project, Message


class ProjectForm(ModelForm):
    class Meta:
        model = Project
        fields = ("name", "status", "due_date", "charge", "client_name", "color")
        # Utilize widgets to create a DateInput that renders as an input with a type of text
        widgets = {
            "due_date": DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
        }

class MessageForm(ModelForm):
    class Meta:
        model=Message
        fields = ("content",)
