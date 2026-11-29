from django.db import models
from django.utils import timezone


class Session(models.Model):
    """One block of focused work."""

    CATEGORY_CHOICES = [
        ("study", "Study"),
        ("coding", "Coding"),
        ("reading", "Reading"),
        ("library", "Library"),
        ("assignment", "Assignment"),
        ("personal", "Personal development"),
    ]

    task_name = models.CharField(max_length=200)
    category = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES,
        default="study",
    )
    planned_minutes = models.PositiveIntegerField(default=0)
    actual_minutes = models.PositiveIntegerField(default=0)
    started_at = models.DateTimeField(default=timezone.now)
    ended_at = models.DateTimeField(null=True, blank=True)
    is_completed = models.BooleanField(default=False)
    focus_rating = models.IntegerField(
        default=0,
        help_text="1 (scattered) to 5 (deeply focused)",
    )
    distraction_count = models.IntegerField(default=0)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-started_at"]

    def __str__(self):
        return f"{self.task_name} ({self.get_category_display()})"


class Habit(models.Model):
    """A habit you want to do every single day."""

    name = models.CharField(max_length=100)
    icon = models.CharField(max_length=10, default="✅")
    is_active = models.BooleanField(default=True)
    order = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.name


class HabitLog(models.Model):
    """One habit's result on one specific day."""

    STATUS_CHOICES = [
        ("done", "Done"),
        ("partial", "Partial"),
        ("missed", "Missed"),
    ]

    habit = models.ForeignKey(
        Habit,
        on_delete=models.CASCADE,
        related_name="logs",
    )
    date = models.DateField()
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default="done",
    )
    note = models.CharField(max_length=200, blank=True)

    class Meta:
        unique_together = [("habit", "date")]

    def __str__(self):
        return f"{self.habit.name} — {self.date} — {self.status}"
