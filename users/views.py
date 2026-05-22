from http import HTTPStatus

from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from users.constants import SKILLS_AUTOCOMPLETE_LIMIT
from users.forms import (
    AuthenticationFormExtended,
    PasswordChangeFormExtended,
    ProfileEditForm,
    UserCreationFormExtended,
)
from users.models import Skill, User
from core.services import paginate_queryset


def register_view(request):
    form = UserCreationFormExtended(request.POST or None)
    if form.is_valid():
        user = form.save()
        login(request, user)
        return redirect('projects:project_list')
    return render(request, 'users/register.html', {'form': form})


def login_view(request):
    form = AuthenticationFormExtended(data=request.POST or None)
    if form.is_valid():
        user = form.get_user()
        login(request, user)
        return redirect('projects:project_list')
    return render(request, 'users/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('projects:project_list')


def user_detail(request, user_id):
    user = get_object_or_404(User, pk=user_id)
    return render(request, 'users/user-details.html', {'user': user})


@login_required
def edit_profile(request):
    form = ProfileEditForm(
        request.POST or None,
        request.FILES or None,
        instance=request.user
    )
    if form.is_valid():
        form.save()
        return redirect('users:user_detail', user_id=request.user.pk)
    return render(request, 'users/edit_profile.html', {'form': form})


@login_required
def change_password(request):
    form = PasswordChangeFormExtended(
        user=request.user,
        data=request.POST or None
    )
    if form.is_valid():
        form.save()
        update_session_auth_hash(request, form.user)
        return redirect('users:user_detail', user_id=request.user.pk)
    return render(request, 'users/change_password.html', {'form': form})


def participants_list(request):
    participants = User.objects.all().order_by('id')
    all_skills = (
        Skill.objects.filter(users__isnull=False)
        .distinct()
        .order_by('name')
    )
    active_skill = request.GET.get('skill', '')

    if active_skill:
        participants = participants.filter(
            skills__name__iexact=active_skill.strip()
        ).distinct()

    page_obj = paginate_queryset(request, participants)

    context = {
        'participants': page_obj,
        'all_skills': all_skills,
        'active_skill': active_skill,
    }
    return render(request, 'users/participants.html', context)


def skills_autocomplete(request):
    query = request.GET.get('q', '')
    skills = Skill.objects.all().order_by('name')
    if query:
        skills = skills.filter(name__icontains=query)
    skills = skills[:SKILLS_AUTOCOMPLETE_LIMIT]
    data = [{'id': skill.pk, 'name': skill.name} for skill in skills]
    return JsonResponse(data, safe=False)


@require_POST
@login_required
def skill_add(request):
    user = request.user
    skill_id = request.POST.get('skill_id')
    skill_name = request.POST.get('name')

    created = False
    added = False

    if skill_id:
        skill = get_object_or_404(Skill, pk=skill_id)
    elif skill_name:
        skill, created = Skill.objects.get_or_create(name=skill_name)
    else:
        return JsonResponse(
            {'error': 'Не указан навык'},
            status=HTTPStatus.BAD_REQUEST
        )

    if not user.skills.filter(pk=skill.pk).exists():
        user.skills.add(skill)
        added = True

    return JsonResponse({
        'skill_id': skill.pk,
        'created': created,
        'added': added
    })


@require_POST
@login_required
def skill_remove(request, skill_id):
    user = request.user
    skill = get_object_or_404(Skill, pk=skill_id)

    if user.skills.filter(pk=skill.pk).exists():
        user.skills.remove(skill)

    return JsonResponse({'status': 'ok'})
