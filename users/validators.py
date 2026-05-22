from django.core.exceptions import ValidationError

from users.models import User


def validate_github_url(url):
    if url and 'github.com' not in url:
        raise ValidationError('Ссылка должна вести на github.com')


def clean_phone_number(phone, instance=None):
    if phone:
        if phone.startswith('8'):
            phone = '+7' + phone[1:]
        elif not phone.startswith('+7'):
            phone = '+7' + phone

        users = User.objects.filter(phone=phone)
        if instance:
            users = users.exclude(pk=instance.pk)
        if users.exists():
            raise ValidationError(
                'Пользователь с таким номером телефона уже существует'
            )

    return phone
