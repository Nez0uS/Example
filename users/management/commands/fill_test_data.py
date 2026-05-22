import json
import random
from pathlib import Path

from django.core.management.base import BaseCommand

from projects.models import Project
from users.models import Skill, User


class Command(BaseCommand):
    help = 'Заполняет базу тестовыми пользователями и проектами из JSON-файла'

    def handle(self, *args, **options):
        json_path = Path(__file__).parent / 'test_data.json'

        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        skills = {}
        for name in data['skills']:
            skill, _ = Skill.objects.get_or_create(name=name)
            skills[name] = skill
        self.stdout.write(f'Создано {len(skills)} навыков')

        users = []
        for i, user_data in enumerate(data['users']):
            user = User.objects.create_user(
                email=f'user{i + 1}@test.com',
                name=user_data['name'],
                surname=user_data['surname'],
                phone=f'+79000000{str(i + 1).zfill(3)}',
                password='testpass123'
            )
            user_skills = random.sample(
                list(skills.values()),
                random.randint(2, 4)
            )
            user.skills.add(*user_skills)
            users.append(user)
        self.stdout.write(f'Создано {len(users)} пользователей')

        statuses = ['open', 'closed']

        for i, project_data in enumerate(data['projects']):
            owner = random.choice(users)
            project = Project.objects.create(
                name=project_data['name'],
                description=project_data['description'],
                owner=owner,
                github_url=f'https://github.com/user/project-{i + 1}',
                status=random.choice(statuses)
            )
            project.participants.add(owner)
            other_users = random.sample(
                [u for u in users if u != owner],
                random.randint(1, 3)
            )
            project.participants.add(*other_users)

        self.stdout.write(self.style.SUCCESS(
            f'Создано {len(data["projects"])} проектов'
        ))
        self.stdout.write(self.style.SUCCESS('Done!'))
