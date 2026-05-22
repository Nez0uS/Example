from django.test import TestCase

from users.models import Skill, User


class UserModelTest(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            email='test@test.com',
            name='Test',
            surname='User',
            phone='+79000000001',
            password='testpass123'
        )

    def test_create_user(self):
        self.assertEqual(self.user.email, 'test@test.com')
        self.assertEqual(self.user.get_full_name(), 'Test User')
        self.assertTrue(self.user.is_active)
        self.assertFalse(self.user.is_staff)

    def test_create_superuser(self):
        admin = User.objects.create_superuser(
            email='admin@test.com',
            name='Admin',
            surname='Adminov',
            phone='+79000000002',
            password='adminpass123'
        )
        self.assertTrue(admin.is_staff)
        self.assertTrue(admin.is_superuser)

    def test_generate_avatar(self):
        self.assertTrue(self.user.avatar)
        self.assertTrue(self.user.avatar.name.startswith('avatars/avatar_'))

    def test_email_unique(self):
        with self.assertRaises(Exception):
            User.objects.create_user(
                email='test@test.com',
                name='Second',
                surname='User',
                phone='+79000000005',
                password='testpass123'
            )


class SkillModelTest(TestCase):

    def test_create_skill(self):
        skill = Skill.objects.create(name='Python')
        self.assertEqual(skill.name, 'Python')
        self.assertEqual(str(skill), 'Python')

    def test_add_skill_to_user(self):
        user = User.objects.create_user(
            email='skill@test.com',
            name='Skill',
            surname='User',
            phone='+79000000006',
            password='testpass123'
        )
        skill = Skill.objects.create(name='Django')
        user.skills.add(skill)
        self.assertIn(skill, user.skills.all())
        self.assertEqual(user.skills.count(), 1)
