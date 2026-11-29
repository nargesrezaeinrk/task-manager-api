from django.contrib import admin

from apps.planner.models import WeeklyPlanner, PlannerCell

@admin.register(WeeklyPlanner)
class WeeklyPlannerAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "created_at",
    )

    search_fields = (
        "user__username",
        "user__email",
    )

    ordering = ("-created_at",)
    

@admin.register(PlannerCell)
class PlannerCellAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "week",
        "updated_at",
    )

    list_filter = ("updated_at",)

    search_fields = (
        "weekly_planner__user__username",
        "weekly_planner__user__email",
    )
