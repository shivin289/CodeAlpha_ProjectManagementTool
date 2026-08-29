from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.db import transaction
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync

from .models import Project, Membership, Column, Task, Comment


def _broadcast(project_id, event_type, payload=None):
    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        f"project_{project_id}",
        {"type": "board.event", "event": event_type, "payload": payload or {}},
    )


def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'projects/landing.html')


@login_required
def dashboard(request):
    projects = Project.objects.filter(members=request.user).distinct().order_by('-created_at')
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        description = request.POST.get('description', '').strip()
        if name:
            project = Project.objects.create(name=name, description=description, owner=request.user)
            Membership.objects.create(project=project, user=request.user, role='owner')
            project.ensure_default_columns()
            messages.success(request, f'Project "{name}" created.')
            return redirect('board', project_id=project.id)
        messages.error(request, "Project name is required.")
    return render(request, 'projects/dashboard.html', {'projects': projects})


def _get_membership_or_404(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    membership = Membership.objects.filter(project=project, user=request.user).first()
    if not membership:
        return None, None
    return project, membership


@login_required
def board(request, project_id):
    project, membership = _get_membership_or_404(request, project_id)
    if not project:
        messages.error(request, "You don't have access to that project.")
        return redirect('dashboard')
    project.ensure_default_columns()
    columns = project.columns.prefetch_related('tasks').all()
    members = project.members.all()
    return render(request, 'projects/board.html', {
        'project': project, 'columns': columns, 'members': members, 'membership': membership,
    })


@login_required
@require_POST
def add_member(request, project_id):
    project, membership = _get_membership_or_404(request, project_id)
    if not project or membership.role != 'owner':
        messages.error(request, "Only the project owner can add members.")
        return redirect('board', project_id=project_id)
    username = request.POST.get('username', '').strip()
    try:
        user = User.objects.get(username=username)
        Membership.objects.get_or_create(project=project, user=user, defaults={'role': 'member'})
        messages.success(request, f"Added {username} to the project.")
        _broadcast(project.id, 'member_added', {'username': username})
    except User.DoesNotExist:
        messages.error(request, f"No user found with username '{username}'.")
    return redirect('board', project_id=project_id)


@login_required
@require_POST
def add_task(request, project_id):
    project, membership = _get_membership_or_404(request, project_id)
    if not project:
        return redirect('dashboard')
    column_id = request.POST.get('column_id')
    title = request.POST.get('title', '').strip()
    column = get_object_or_404(Column, id=column_id, project=project)
    if title:
        assignee_id = request.POST.get('assignee') or None
        task = Task.objects.create(
            project=project, column=column, title=title,
            description=request.POST.get('description', ''),
            priority=request.POST.get('priority', 'medium'),
            due_date=request.POST.get('due_date') or None,
            assignee_id=assignee_id,
            created_by=request.user,
        )
        _broadcast(project.id, 'task_created', {
            'task_id': task.id, 'column_id': column.id, 'title': task.title,
        })
        messages.success(request, f'Task "{title}" added to {column.name}.')
    return redirect('board', project_id=project_id)


@login_required
@require_POST
def move_task(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    project, membership = _get_membership_or_404(request, task.project_id)
    if not project:
        return JsonResponse({'error': 'forbidden'}, status=403)
    new_column_id = request.POST.get('column_id')
    new_column = get_object_or_404(Column, id=new_column_id, project=project)
    with transaction.atomic():
        task.column = new_column
        task.save(update_fields=['column'])
    _broadcast(project.id, 'task_moved', {'task_id': task.id, 'column_id': new_column.id})
    return JsonResponse({'ok': True})


@login_required
def task_detail(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    project, membership = _get_membership_or_404(request, task.project_id)
    if not project:
        messages.error(request, "You don't have access to that task.")
        return redirect('dashboard')

    if request.method == 'POST':
        content = request.POST.get('content', '').strip()
        if content:
            Comment.objects.create(task=task, author=request.user, content=content)
            _broadcast(project.id, 'comment_added', {'task_id': task.id})
            return redirect('task_detail', task_id=task.id)

    comments = task.comments.select_related('author').all()
    members = project.members.all()
    return render(request, 'projects/task_detail.html', {
        'task': task, 'project': project, 'comments': comments, 'members': members,
    })


@login_required
@require_POST
def delete_task(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    project, membership = _get_membership_or_404(request, task.project_id)
    if not project:
        return redirect('dashboard')
    project_id = project.id
    task.delete()
    _broadcast(project_id, 'task_deleted', {'task_id': task_id})
    messages.success(request, "Task deleted.")
    return redirect('board', project_id=project_id)
