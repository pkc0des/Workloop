from django import forms
from django.forms import ModelForm, DateInput

from accounts.models import User
from .models import Project, Message

class ProjectForm(ModelForm):
    client = forms.ModelChoiceField(
        queryset=User.objects.filter(role=User.Role.CLIENT),
        to_field_name="email",
        required=False,
        error_messages={"invalid_choice": "No client account uses that email."}
    )
    
    class Meta:
        model = Project
        fields = ("name", "status", "due_date", "charge", "client", "color")
        # Utilize widgets to create a DateInput that renders as an input with a type of text
        widgets = {
            "due_date": DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
        }

class MessageForm(ModelForm):
    class Meta:
        model=Message
        fields = ("content", "image")
