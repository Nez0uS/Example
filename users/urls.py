from django.urls import path

from users import views

app_name = 'users'

urlpatterns = [
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('list/', views.participants_list, name='participants_list'),
    path('edit/', views.edit_profile, name='edit_profile'),
    path('change-password/', views.change_password, name='change_password'),
    path('skills/', views.skills_autocomplete, name='skills_autocomplete'),
    path('skills/add/', views.skill_add, name='skill_add'),
    path(
        'skills/<int:skill_id>/remove/',
        views.skill_remove,
        name='skill_remove'
    ),
    path('<int:user_id>/', views.user_detail, name='user_detail'),
]
