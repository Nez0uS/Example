from django import forms
from django.contrib.auth.forms import (
    AuthenticationForm,
    PasswordChangeForm,
    UserCreationForm,
)
from django.core.validators import RegexValidator

from team_finder.constants import (
    MAX_LENGTH_NAME,
    MAX_LENGTH_PHONE,
    PHONE_REGEX,
)
from users.models import User
from users.validators import clean_phone_number, validate_github_url


class UserCreationFormExtended(UserCreationForm):
    name = forms.CharField(
        max_length=MAX_LENGTH_NAME,
        label='Имя',
        widget=forms.TextInput(attrs={'placeholder': 'Имя'})
    )
    surname = forms.CharField(
        max_length=MAX_LENGTH_NAME,
        label='Фамилия',
        widget=forms.TextInput(attrs={'placeholder': 'Фамилия'})
    )
    email = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={'placeholder': 'Email'})
    )
    phone = forms.CharField(
        max_length=MAX_LENGTH_PHONE,
        label='Телефон',
        widget=forms.TextInput(attrs={'placeholder': '+7XXXXXXXXXX'}),
        validators=[
            RegexValidator(
                regex=PHONE_REGEX,
                message='Введите номер в формате +7XXXXXXXXXX или 8XXXXXXXXXX'
            )
        ]
    )
    password1 = forms.CharField(
        label='Пароль',
        widget=forms.PasswordInput(attrs={'placeholder': 'Пароль'})
    )
    password2 = forms.CharField(
        label='Подтверждение пароля',
        widget=forms.PasswordInput(attrs={'placeholder': 'Подтвердите пароль'})
    )

    class Meta:
        model = User
        fields = ('name', 'surname', 'email', 'phone', 'password1', 'password2')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.name = self.cleaned_data['name']
        user.surname = self.cleaned_data['surname']
        user.phone = self.cleaned_data['phone']
        if commit:
            user.save()
        return user


class AuthenticationFormExtended(AuthenticationForm):
    username = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={'placeholder': 'Email', 'autofocus': True})
    )
    password = forms.CharField(
        label='Пароль',
        widget=forms.PasswordInput(attrs={'placeholder': 'Пароль'})
    )

    error_messages = {
        'invalid_login': 'Неверный email или пароль',
        'inactive': 'Этот аккаунт неактивен',
    }


class ProfileEditForm(forms.ModelForm):
    phone = forms.CharField(
        max_length=MAX_LENGTH_PHONE,
        label='Телефон',
        widget=forms.TextInput(attrs={'placeholder': '+7XXXXXXXXXX'}),
        validators=[
            RegexValidator(
                regex=PHONE_REGEX,
                message='Номер телефона должен быть в формате +7XXXXXXXXXX или 8XXXXXXXXXX'
            )
        ]
    )
    github_url = forms.URLField(
        label='GitHub',
        widget=forms.URLInput(attrs={'placeholder': 'https://github.com/username'}),
        required=False,
        validators=[validate_github_url]
    )

    class Meta:
        model = User
        fields = ('name', 'surname', 'avatar', 'phone', 'github_url', 'about')
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'Имя'}),
            'surname': forms.TextInput(attrs={'placeholder': 'Фамилия'}),
            'about': forms.Textarea(
                attrs={'rows': 4, 'placeholder': 'Расскажите о себе'}
            ),
        }
        labels = {
            'name': 'Имя',
            'surname': 'Фамилия',
            'avatar': 'Аватар',
            'about': 'О себе',
        }

    def clean_phone(self):
        return clean_phone_number(
            self.cleaned_data.get('phone'),
            self.instance
        )

    def clean_github_url(self):
        url = self.cleaned_data.get('github_url')
        validate_github_url(url)
        return url


class PasswordChangeFormExtended(PasswordChangeForm):
    old_password = forms.CharField(
        label='Текущий пароль',
        widget=forms.PasswordInput(attrs={'placeholder': 'Текущий пароль'})
    )
    new_password1 = forms.CharField(
        label='Новый пароль',
        widget=forms.PasswordInput(attrs={'placeholder': 'Новый пароль'})
    )
    new_password2 = forms.CharField(
        label='Подтверждение нового пароля',
        widget=forms.PasswordInput(attrs={'placeholder': 'Подтвердите новый пароль'})
    )
