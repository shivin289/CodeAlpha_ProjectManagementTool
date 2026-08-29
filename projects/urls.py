from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('project/<int:project_id>/', views.board, name='board'),
    path('project/<int:project_id>/add-member/', views.add_member, name='add_member'),
    path('project/<int:project_id>/add-task/', views.add_task, name='add_task'),
    path('task/<int:task_id>/', views.task_detail, name='task_detail'),
    path('task/<int:task_id>/move/', views.move_task, name='move_task'),
    path('task/<int:task_id>/delete/', views.delete_task, name='delete_task'),
]
