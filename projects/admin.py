from django.contrib import admin
from .models import Project, Membership, Column, Task, Comment


class MembershipInline(admin.TabularInline):
    model = Membership
    extra = 0


class ColumnInline(admin.TabularInline):
    model = Column
    extra = 0


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'owner', 'created_at')
    inlines = [MembershipInline, ColumnInline]


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('title', 'project', 'column', 'assignee', 'priority', 'due_date')
    list_filter = ('project', 'priority', 'column')


admin.site.register(Comment)
