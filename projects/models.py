from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class Skill(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name


class Project(models.Model):
    STATUS_CHOICES = (
        ('active', 'Активен'),
        ('completed', 'Завершён'),
        ('frozen', 'Заморожен'),
    )

    title = models.CharField(max_length=200, verbose_name='Название')
    description = models.TextField(verbose_name='Описание')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active', verbose_name='Статус')
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='projects', verbose_name='Автор')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')
    skills = models.ManyToManyField(Skill, related_name='projects', blank=True, verbose_name='Необходимые навыки')
    participants = models.ManyToManyField(User, related_name='participating_projects', blank=True, verbose_name='Участники')

    def __str__(self):
        return self.title
