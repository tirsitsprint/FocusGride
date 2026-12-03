from django.http import JsonResponse
from django.shortcuts import render
from datetime import timedelta
from django.utils import timezone
from django.views.decorators.http import require_GET
from django.db.models import Sum, Count, Q


def habits_grid(request):
    """Contribution grid coloured by habit completion fraction."""
    return render(request, "tracker/habit_grid.html", {"kind": "habits"})


def todo_grid(request):
    """Contribution grid coloured by to-do completion fraction."""
    return render(request, "tracker/todo_grid.html", {"kind": "todo"})


@require_GET
def api_grid_data(request):
    """Per-day: focused minutes, habits done/total, todos done/total."""
    from .models import Session, Habit, HabitLog, Todo

    days = int(request.GET.get("days", 365))
    today = timezone.localdate()
    start = today - timedelta(days=days - 1)

    # Focus minutes per day
    minutes_by_day = {}
    focus_rows = (
        Session.objects.filter(
            started_at__date__gte=start,
            started_at__date__lte=today,
            is_completed=True,
        )
        .values("started_at__date")
        .annotate(minutes=Sum("actual_minutes"))
    )
    for row in focus_rows:
        minutes_by_day[row["started_at__date"]] = int(row["minutes"] or 0)

    # Habits
    habit_total = Habit.objects.filter(is_active=True).count()
    habits_by_day = {}
    habit_rows = (
        HabitLog.objects.filter(date__gte=start, date__lte=today, status="done")
        .values("date")
        .annotate(c=Count("id"))
    )
    for row in habit_rows:
        habits_by_day[row["date"]] = row["c"]

    # Todos
    todo_total_by_day = {}
    todo_done_by_day = {}
    todo_rows = (
        Todo.objects.filter(date__gte=start, date__lte=today)
        .values("date")
        .annotate(
            total=Count("id"),
            done=Count("id", filter=Q(completed=True)),
        )
    )
    for row in todo_rows:
        todo_total_by_day[row["date"]] = row["total"]
        todo_done_by_day[row["date"]] = row["done"]

    # Merge into a continuous date range
    data = []
    day = start
    while day <= today:
        data.append({
            "date": day.isoformat(),
            "minutes": minutes_by_day.get(day, 0),
            "habits_done": habits_by_day.get(day, 0),
            "habits_total": habit_total,
            "todo_done": todo_done_by_day.get(day, 0),
            "todo_total": todo_total_by_day.get(day, 0),
        })
        day += timedelta(days=1)

    return JsonResponse({"days": days, "data": data})


