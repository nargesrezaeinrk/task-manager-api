from django.db import models
from django.conf import settings
from django.utils import timezone


class Task(models.Model):
    
    class Status(models.TextChoices):
        TODO = "TODO", "To Do"
        IN_PROGRESS = "IN_PROGRESS", "In Progress"
        COMPLETED = "COMPLETED", 'Completed'

    class Priority(models.TextChoices):
        LOW = "LOW", "Low"
        MEDIUM = "MEDIUM", "Medium"
        HIGH = "HIGH", "High"

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete = models.CASCADE,
        related_name = "tasks",
    )
    
    title = models.CharField(
        max_length=200,
    )
    
    description = models.TextField(
        blank=True,
    )
    
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.TODO,
    )
    
    previous_status = models.CharField(
        max_length=20,
        choices=Status.choices,
        null=True,
        blank=True,
    )

    priority = models.CharField(
        max_length=10,
        choices=Priority.choices,
        default=Priority.LOW,
    )
    
    due_date = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    labels = models.ManyToManyField(
        "Label",
        blank=True,
        related_name="tasks",    
    )

    def save(self, *args, **kwargs):
        if self.status == self.Status.COMPLETED:
            if self.completed_at is None:
                self.completed_at = timezone.now()
        else:
            self.completed_at = None
            
        update_fields = kwargs.get("update_fields")
        
        if update_fields is not None:
            kwargs["update_fields"] = set(update_fields) | {"completed_at"}

        super().save(*args, **kwargs)
        
    def __str__(self):
        return self.title
    

class Label(models.Model):
    name = models.CharField(max_length=100)
    
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete = models.CASCADE,
        related_name = "labels",
    )

    color = models.CharField(max_length=7, default="#7897B8")

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields = ["owner", "name"],
                name = "unique_label_per_user"
            )
        ]