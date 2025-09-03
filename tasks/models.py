from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _


class Task(models.Model):
    """
    Task model representing a user's task with various attributes and status tracking.
    Includes fields for title, description, status, priority, due dates, and user association.
    """

    # Status choices for task progression
    class Status(models.TextChoices):
        PENDING = "pending", _("Pending")
        COMPLETED = "completed", _("Completed")
        IN_PROGRESS = "in_progress", _("In Progress")
        CANCELLED = "cancelled", _("Cancelled")

    # Priority levels for task importance
    class Priority(models.TextChoices):
        LOW = "low", _("Low")
        MEDIUM = "medium", _("Medium")
        HIGH = "high", _("High")
        URGENT = "urgent", _("Urgent")

    # Basic task information fields
    title = models.CharField(_("title"), max_length=200)
    description = models.TextField(_("description"), blank=True)

    # Status and priority tracking fields
    status = models.CharField(
        _("status"), max_length=20, choices=Status.choices, default=Status.PENDING
    )
    priority = models.CharField(
        _("priority"), max_length=20, choices=Priority.choices, default=Priority.MEDIUM
    )

    # Date-related fields for task management
    due_date = models.DateTimeField(_("due date"), null=True, blank=True)
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("updated at"), auto_now=True)

    # Foreign key relationship to User model for task ownership
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="tasks",
        verbose_name=_("user"),
    )

    class Meta:
        verbose_name = _("task")
        verbose_name_plural = _("tasks")
        ordering = ["-created_at"]  # Most recent tasks first
        indexes = [
            models.Index(fields=["status", "priority"]),  # Composite index for filtering
            models.Index(fields=["due_date"]),  # Index for due date queries
        ]

    def __str__(self):
        """String representation of the Task model."""
        return f"{self.title} - {self.get_status_display()}"

    def is_overdue(self):
        """
        Check if the task is overdue.
        
        Returns:
            bool: True if the task has a due date that has passed and is not completed,
                  False otherwise
        """
        if self.due_date:
            from django.utils import timezone

            return (
                self.due_date < timezone.now() and self.status != Task.Status.COMPLETED
            )
        return False