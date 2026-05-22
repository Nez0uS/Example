from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from users.models import Skill, User


@admin.register(User)
class UserAdminExtended(UserAdmin):
    list_display = (
        'email', 'name', 'surname', 'skills_list',
        'is_staff', 'is_active'
    )
    search_fields = ('email', 'name', 'surname')
    ordering = ('email',)

    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Личная информация', {
            'fields': (
                'name', 'surname', 'avatar', 'phone',
                'github_url', 'about', 'skills'
            )
        }),
        ('Разрешения', {
            'fields': (
                'is_active', 'is_staff', 'is_superuser',
                'groups', 'user_permissions'
            )
        }),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': (
                'email', 'name', 'surname', 'phone',
                'password1', 'password2'
            ),
        }),
    )

    @admin.display(description='Навыки')
    def skills_list(self, obj):
        return ', '.join(obj.skills.values_list('name', flat=True))


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)
