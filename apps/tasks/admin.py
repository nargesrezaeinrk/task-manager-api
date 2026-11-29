from django.contrib import admin

from apps.tasks.models import Task, Label


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "title",
        "owner",
        "status",
        "priority",
        "due_date",
        "created_at",
    )
    
    list_filter = (
        "status",
        "priority",
    )
    
    search_fields = (
        "title",
        "description",
        "owner__username",
        "owner__email",
    )

    ordering = ("-created_at",)


@admin.register(Label)
class LabelAdmin(admin.ModelAdmin):
    list_display = ("name", "owner")

    search_fields = (
        "name",
        "owner__username",
        "owner__email",
    )
