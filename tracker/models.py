from django.db import models
from django.utils import timezone


class Session(models.Model):
    """One focus session. The database is the source of truth."""

    CATEGORY_CHOICES = [
        ("study", "Study"),
        ("code", "Coding"),
        ("reading", "Reading"),
        ("admin", "Admin"),
        ("break", "Break"),
        ("other", "Other"),
    ]

    task_name = models.CharField(max_length=200)
    category = models.CharField(
        max_length=20, choices=CATEGORY_CHOICES, default="study"
    )
    planned_minutes = models.PositiveIntegerField(default=25)

    started_at = models.DateTimeField(default=timezone.now)
    ended_at = models.DateTimeField(null=True, blank=True)

    # Total time banked across all completed runs.
    elapsed_seconds = models.PositiveIntegerField(default=0)
    # Set while the timer is actively running.
    last_resumed_at = models.DateTimeField(null=True, blank=True)

    actual_minutes = models.PositiveIntegerField(default=0)
    is_completed = models.BooleanField(default=False)

    class Meta:
        ordering = ["-started_at"]
        indexes = [
            models.Index(fields=["started_at"]),
            models.Index(fields=["is_completed"]),
        ]

    def __str__(self):
        return f"{self.task_name} ({self.category})"

    @property
    def is_running(self):
        """True while a run is in progress (computed, never stored)."""
        return self.last_resumed_at is not None and not self.is_completed


class Habit(models.Model):
    """A recurring habit the user wants to track daily."""

    name = models.CharField(max_length=100)
    icon = models.CharField(max_length=8, default="⭐")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.name


class HabitLog(models.Model):
    """One habit's status on one day: done / partial / missed."""

    STATUS_CHOICES = [
        ("done", "Done"),
        ("partial", "Partial"),
        ("missed", "Missed"),
    ]

    habit = models.ForeignKey(
        Habit, on_delete=models.CASCADE, related_name="logs"
    )
    date = models.DateField(default=timezone.localdate)
    status = models.CharField(
        max_length=10, choices=STATUS_CHOICES, default="done"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["date", "habit_id"]
        constraints = [
            models.UniqueConstraint(
                fields=["habit", "date"], name="unique_habit_per_day"
            )
        ]
        indexes = [
            models.Index(fields=["date"]),
        ]

    def __str__(self):
        return f"{self.habit.name} on {self.date}: {self.status}"


class Todo(models.Model):
    """A single to-do item, tracked per day."""

    title = models.CharField(max_length=200)
    completed = models.BooleanField(default=False)
    date = models.DateField(default=timezone.localdate)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["date", "completed", "id"]
        indexes = [
            models.Index(fields=["date"]),
        ]

    def __str__(self):
        mark = "x" if self.completed else " "
        return f"[{mark}] {self.title}"
