import io
import os
import random

from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.core.files.base import ContentFile
from django.db import models
from django.utils import timezone
from PIL import Image, ImageDraw, ImageFont

from team_finder.constants import (
    MAX_LENGTH_ABOUT,
    MAX_LENGTH_NAME,
    MAX_LENGTH_PHONE,
    MAX_LENGTH_SKILL_NAME,
)
from users.constants import (
    AVATAR_FORMAT,
    AVATAR_FONT_SIZE,
    AVATAR_SIZE,
    AVATAR_TEXT_COLOR,
    BBOX_ANCHOR,
    DEFAULT_FONT_PATH,
    FONT_PATHS,
    PASTEL_COLORS,
)
from users.managers import UserManager


class Skill(models.Model):
    name = models.CharField(
        max_length=MAX_LENGTH_SKILL_NAME,
        verbose_name='Название навыка'
    )

    class Meta:
        verbose_name = 'Навык'
        verbose_name_plural = 'Навыки'
        ordering = ['name']

    def __str__(self):
        return self.name


class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(
        unique=True,
        verbose_name='Email'
    )
    name = models.CharField(
        max_length=MAX_LENGTH_NAME,
        verbose_name='Имя'
    )
    surname = models.CharField(
        max_length=MAX_LENGTH_NAME,
        verbose_name='Фамилия'
    )
    avatar = models.ImageField(
        upload_to='avatars/',
        verbose_name='Аватар',
        blank=True
    )
    phone = models.CharField(
        max_length=MAX_LENGTH_PHONE,
        verbose_name='Телефон'
    )
    github_url = models.URLField(
        blank=True,
        verbose_name='GitHub'
    )
    about = models.TextField(
        max_length=MAX_LENGTH_ABOUT,
        blank=True,
        verbose_name='О себе'
    )
    skills = models.ManyToManyField(
        Skill,
        blank=True,
        related_name='users',
        verbose_name='Навыки'
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name='Активный'
    )
    is_staff = models.BooleanField(
        default=False,
        verbose_name='Администратор'
    )
    date_joined = models.DateTimeField(
        default=timezone.now,
        verbose_name='Дата регистрации'
    )

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['name', 'surname']

    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'
        ordering = ['email']

    def __str__(self):
        return self.get_full_name()

    def get_full_name(self):
        return f'{self.name} {self.surname}'

    def save(self, *args, **kwargs):
        is_new = not self.pk
        super().save(*args, **kwargs)

        if is_new and not self.avatar:
            self._generate_avatar()
            super().save(update_fields=['avatar'])

    def _generate_avatar(self):
        bg_color = random.choice(PASTEL_COLORS)
        letter = self.name[0].upper() if self.name else '?'

        img = Image.new('RGB', AVATAR_SIZE, color=bg_color)
        draw = ImageDraw.Draw(img)

        font_size = AVATAR_FONT_SIZE
        font = None

        for font_path in FONT_PATHS:
            if os.path.exists(font_path):
                try:
                    font = ImageFont.truetype(font_path, font_size)
                    break
                except Exception:
                    continue

        if font is None:
            try:
                font = ImageFont.truetype(DEFAULT_FONT_PATH, font_size)
            except Exception:
                font = ImageFont.load_default()

        bbox = draw.textbbox(BBOX_ANCHOR, letter, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]

        x = (AVATAR_SIZE[0] - text_width) / 2 - bbox[0]
        y = (AVATAR_SIZE[1] - text_height) / 2 - bbox[1]

        draw.text((x, y), letter, fill=AVATAR_TEXT_COLOR, font=font)

        buffer = io.BytesIO()
        img.save(buffer, format=AVATAR_FORMAT)
        filename = f'avatar_{self.pk}.png'
        self.avatar.save(filename, ContentFile(buffer.getvalue()), save=False)
