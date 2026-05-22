from django import forms

from projects.models import Project, STATUS_CHOICES
from users.validators import validate_github_url


class ProjectForm(forms.ModelForm):
    github_url = forms.URLField(
        label='GitHub',
        widget=forms.URLInput(
            attrs={'placeholder': 'https://github.com/user/repo'}
        ),
        required=False,
        validators=[validate_github_url]
    )

    class Meta:
        model = Project
        fields = ('name', 'description', 'github_url', 'status')
        widgets = {
            'name': forms.TextInput(
                attrs={'placeholder': 'Название проекта'}
            ),
            'description': forms.Textarea(
                attrs={'rows': 5, 'placeholder': 'Описание проекта'}
            ),
            'status': forms.Select(choices=STATUS_CHOICES),
        }
        labels = {
            'name': 'Название проекта',
            'description': 'Описание',
            'status': 'Статус',
        }
