from django.urls import path

from . import views

urlpatterns = [
    path(
        "",
        views.planner_dashboard,
        name="planner-dashboard",
    ),
    path(
        "create/",
        views.create_weekly_planner_view,
        name="create-weekly-planner",
    ),
    path(
        "week/<int:pk>/",
        views.weekly_planner_detail,
        name="weekly-planner-detail",
    ),
    path(
        "week/<int:pk>/save/",
        views.save_weekly_planner,
        name="save-weekly-planner",
    ),
    path(
        "week/<int:pk>/delete/",
        views.delete_weekly_planner,
        name="delete-weekly-planner",
    ),    
]