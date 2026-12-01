from django.db import models


class Habit(models.Model):
    """One of the daily habits you want to keep."""

    name = models.CharField(max_length=100)
    icon = models.CharField(max_length=10, default="⭐")
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.name


class HabitLog(models.Model):
    """Records whether a habit was done on a given date."""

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
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="done")
    note = models.TextField(blank=True)

    class Meta:
        unique_together = ("habit", "date")
        ordering = ["date"]
        indexes = [models.Index(fields=["date"])]

    def __str__(self):
        return f"{self.habit.name} — {self.date} — {self.status}"

class Session(models.Model):
    """One focus block."""

    CATEGORY_CHOICES = [
        ("study", "Study"),
        ("work", "Work"),
        ("personal", "Personal"),
        ("other", "Other"),
    ]

    task_name = models.CharField(max_length=200)
    category = models.CharField(
        max_length=20, choices=CATEGORY_CHOICES, default="study"
    )
    planned_minutes = models.IntegerField(default=25)
    actual_minutes = models.IntegerField(default=0, null=True, blank=True)
    is_completed = models.BooleanField(default=False)

    # --- timer state ---
    elapsed_seconds = models.IntegerField(default=0)
    last_resumed_at = models.DateTimeField(null=True, blank=True)
    ended_at = models.DateTimeField(null=True, blank=True)

    started_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True)

    def __str__(self):
        return f"{self.task_name} ({self.category})"

    @property
    def is_running(self):
        """True while the timer is ticking: started, not paused, not finished."""
        return self.last_resumed_at is not None and self.ended_at is None
