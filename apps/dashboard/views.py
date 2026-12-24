from django.shortcuts import redirect, render, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth import update_session_auth_hash
from django.views.decorators.http import require_POST
from datetime import datetime, time, timedelta
from django.db.models import Count, Q
from django.db.models.functions import TruncDate
from django.utils import timezone


from apps.dashboard.forms import (
    ChangePasswordForm,
    LoginForm,
    ProfileForm,
    RegistrationForm,
    TaskForm,
    TaskEditForm,
)

from apps.tasks.models import Task


User = get_user_model()


def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    
    if request.method=="POST":
        form = LoginForm(request.POST)
        
        if form.is_valid():
            email = form.cleaned_data["email"]
            password = form.cleaned_data["password"]
            
            user = authenticate(
                request,
                email=email,
                password=password,
            )

            if user is not None:
                login(request, user)
                return redirect("dashboard")
            
            form.add_error(
                None,
                "Invalid email or password.",
            )
    else:
        form = LoginForm()

    return render(
        request,
        "dashboard/login.html",
        {"form": form},
    )
    
    return render(request, "dashboard/login.html")


@login_required
def logout_view(request):
    if request.method=="POST":
        logout(request)
        return redirect("home")
    
    return redirect("dashboard")


@login_required 
def dashboard(request):
    now = timezone.now()
    today = timezone.localdate()
    current_tz = timezone.get_current_timezone()
    
    today_start = timezone.make_aware(
        datetime.combine(today, time.min),
        current_tz,
    )

    tomorrow_start = today_start + timedelta(days=1)
    week_start_date = today - timedelta(days=today.weekday())
    next_week_start_date = week_start_date + timedelta(days=7)
    
    week_start = timezone.make_aware(
        datetime.combine(week_start_date, time.min),
        current_tz,
    )
    
    next_week_start = timezone.make_aware(
        datetime.combine(next_week_start_date, time.min),
        current_tz,
    )

    user_tasks = Task.objects.filter(owner=request.user)

    task_counts = user_tasks.aggregate(
        total_tasks = Count("id"),
        todo_tasks = Count(
            "id",
            filter=Q(status=Task.Status.TODO),
        ),
        in_progress_tasks=Count(
            "id",
            filter=Q(status=Task.Status.IN_PROGRESS),
        ),
        completed_tasks=Count(
            "id",
            filter=Q(status=Task.Status.COMPLETED),
        ),
    )

    total_tasks = task_counts["total_tasks"]
    completed_tasks = task_counts["completed_tasks"]

    completion_percentage = (
        round(completed_tasks/total_tasks * 100)
        if total_tasks
        else 0
    )
    
    active_tasks = user_tasks.exclude(
        status = Task.Status.COMPLETED,    
    )

    overdue_tasks = active_tasks.filter(
        due_date__lt=now,    
    ).order_by("due_date")

    overdue_count = overdue_tasks.count()

    due_today_count = active_tasks.filter(
        due_date__gte=today_start,
        due_date__lt=tomorrow_start,
    ).count()

    upcoming_tasks = active_tasks.filter(
        due_date__gte=now,
    ).order_by("due_date")[:4]

    priority_breakdown = active_tasks.aggregate(
        high=Count(
            "id",
            filter=Q(priority=Task.Priority.HIGH),
        ),
        medium=Count(
            "id",
            filter=Q(priority=Task.Priority.MEDIUM),
        ),
        low=Count(
            "id",
            filter=Q(priority=Task.Priority.LOW),
        ),
    )

    completed_this_week = user_tasks.filter(
        status=Task.Status.COMPLETED,
        completed_at__gte=week_start,
        completed_at__lt=next_week_start,
    ).count()

    daily_completions = (
        user_tasks.filter(
            status=Task.Status.COMPLETED,
            completed_at__gte=week_start,
            completed_at__lt=next_week_start,
        )
        .annotate(
            day=TruncDate(
                "completed_at",
                tzinfo=current_tz,
            )
        )
        .values("day")
        .annotate(count=Count("id"))
        .order_by("day")
    )

    completion_counts = {
        item["day"]: item["count"]
        for item in daily_completions
    }
    
    max_weekly_completions = max(completion_counts.values(), default=0)

    weekly_activity = [
        {
            "date": week_start_date + timedelta(days=i),
            "label": (week_start_date + timedelta(days=i)).strftime("%a"),
            "count": completion_counts.get(
                week_start_date + timedelta(days=i),
                0,
            ),
            "height_percentage": (
                round(
                    completion_counts.get(
                        week_start_date + timedelta(days=i),
                        0,
                    ) / max_weekly_completions * 100
                )
                if max_weekly_completions
                else 0
            ),
        }
        for i in range(7)
    ]

    context = {
        "tasks": user_tasks.order_by("-created_at")[:5],
        "total_tasks": total_tasks,
        "todo_tasks": task_counts["todo_tasks"],
        "in_progress_tasks": task_counts["in_progress_tasks"],
        "completed_tasks": completed_tasks,
        "completion_percentage": completion_percentage,
        "overdue_count": overdue_count,
        "overdue_tasks": overdue_tasks[:3],
        "due_today_count": due_today_count,
        "upcoming_tasks": upcoming_tasks,
        "priority_breakdown": priority_breakdown,
        "completed_this_week": completed_this_week,
        "weekly_activity": weekly_activity,
        "week_start_date": week_start_date,
        "week_end_date": next_week_start - timedelta(days=1),
    }

    return render(
        request,
        "dashboard/dashboard.html",
        context,
    )


@login_required
def create_task(request):
    if request.method=="POST":
        form = TaskForm(request.POST, user=request.user)

        if form.is_valid():
            task = form.save(commit=False)
            task.owner = request.user
            task.save()
            form.save_m2m()
            
            messages.success(
                request,
                "Task created successfully.",
            )
            return redirect("dashboard")
    
    else:
        form = TaskForm(user=request.user)
    
    return render(
        request,
        "dashboard/create_task.html",
        {"form": form},
    )


@login_required
def task_detail(request, pk):
    task = get_object_or_404(
        Task,
        pk=pk,
        owner=request.user,
    )

    return render(
        request,
        "dashboard/task_detail.html",  
        {"task": task}
    )


@login_required
def edit_task(request, pk):
    task = get_object_or_404(
        Task,
        pk=pk,
        owner = request.user,
    )
    
    if request.method=="POST":
        form = TaskEditForm(
            request.POST,
            instance=task,
            user=request.user,
        )
        
        if form.is_valid():
            form.save()
            
            messages.success(
                request,
                "Task updated successfully.",
            )
            
            return redirect(
                "task-detail",
                pk=task.pk
            )
    else:
        form = TaskEditForm(
            instance=task,
            user=request.user,
        )
        
    return render(
        request,
        "dashboard/edit_task.html",
        {"form": form,"task": task},
    )
            

@login_required
def delete_task(request, pk):
    task = get_object_or_404(
        Task,
        pk=pk,
        owner = request.user,
    )
    
    if request.method=="POST":
        task.delete()

        messages.success(
            request,
            "Task deleted successfully.",
        )
        
        return redirect("dashboard")
    
    return render(
        request,
        "dashboard/delete_task.html",
        {"task": task},
    )


def register_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    
    if request.method=="POST":
        form = RegistrationForm(request.POST)
        
        if form.is_valid():
            user = User.objects.create_user(
                username = form.cleaned_data["username"],
                email = form.cleaned_data["email"],
                password = form.cleaned_data["password"],  
            )
            
            login(request, user)
            
            messages.success(
                request,
                "Your account has been created.",
            )
            
            return redirect("dashboard")
    else:
        form = RegistrationForm()
        
    return render(
        request,
        "dashboard/register.html",
        {"form": form}
    )


@login_required
def profile(request):
    if request.method=="POST":
        form = ProfileForm(
            request.POST,
            request.FILES,
            instance=request.user,
        )
        
        if form.is_valid():
            form.save()
            messages.success(
                request,
                "Profile updated successfully.",
            )
            
            return redirect("profile")
    else:
        form = ProfileForm(instance=request.user)
        
    return render(
        request,
        "dashboard/profile.html",
        {"form": form},
    )


@login_required
def change_password(request):
    if request.method=="POST":
        form = ChangePasswordForm(
            request.POST,
            user=request.user,
        )
        
        if form.is_valid():
            request.user.set_password(
                form.cleaned_data["new_password"]    
            )
            request.user.save()
            
            update_session_auth_hash(
                request,
                request.user,
            )
            
            messages.success(
                request,
                "Your password has been changed successfully.",
            )
            
            return redirect("profile")
    else:
        form = ChangePasswordForm(user=request.user)

    return render(
        request,
        "dashboard/change_password.html",
        {"form": form},
     )


@login_required
@require_POST
def complete_task(request, pk):
    task = get_object_or_404(
        Task,
        pk=pk,
        owner = request.user,
    )
    
    if task.status != Task.Status.COMPLETED:
        task.previous_status = task.status
        task.status = Task.Status.COMPLETED
        task.save(update_fields=["status", "previous_status", "updated_at"])
        
        messages.success(
            request,
            "Task marked as completed.",    
        )
        
    return redirect("task-list")


@login_required
@require_POST
def undo_complete_task(request, pk):
    task = get_object_or_404(
        Task,
        pk=pk,
        owner=request.user,
    )

    if (
        task.status == Task.Status.COMPLETED
        and task.previous_status is not None
    ):
        task.status = task.previous_status
        task.previous_status = None
        task.save(update_fields=["status", "previous_status", "updated_at"])

        messages.success(
            request,
            "Task completion undone.",
        )
        
    return redirect('task-list')


@login_required
def task_list(request):
    tasks = Task.objects.filter(
        owner = request.user   
    ).order_by("-updated_at")
    
    organize = request.GET.get("organize") == "true"

    if organize:
        tasks = sorted(
            tasks,
            key=lambda task: task.status==Task.Status.COMPLETED
        )

    return render(
        request,
        "dashboard/task_list.html",
        {
            "tasks": tasks,
            "organize": organize,
        },
    )


def home(request):
    return render(request, 'dashboard/home.html')









