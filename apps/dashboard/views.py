from django.shortcuts import redirect, render, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth import update_session_auth_hash
from django.views.decorators.http import require_POST

from apps.dashboard.forms import (
    ChangePasswordForm,
    LoginForm,
    ProfileForm,
    RegistrationForm,
    TaskForm,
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
    tasks = Task.objects.filter(
        owner = request.user    
    ).order_by("-created_at")
    
    context = {
        "tasks": tasks[:5],
        "total_tasks": tasks.count(),
        "todo_tasks": tasks.filter(
            status=Task.Status.TODO
        ).count(),
        "in_progress_tasks": tasks.filter(
            status = Task.Status.IN_PROGRESS    
        ).count(),
        "completed_tasks": tasks.filter(
            status=Task.Status.COMPLETED,
        ).count()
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
        form = TaskForm(request.POST, instance=task)
        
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
        form = TaskForm(instance=task)
        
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
    
    return render(
        request,
        "dashboard/task_list.html",
        {"tasks": tasks},
    )

def home(request):
    return render(request, 'dashboard/home.html')









