"""Views for FocusGrid: dashboard, timer, habits, and the contribution grid."""
import json
from datetime import date, timedelta

from django.db.models import Sum
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from .models import Habit, HabitLog, Session


# ---------- Pages ----------

def dashboard(request):
    """The dashboard: today's stats, recent sessions, and a 14-day mini grid."""
    today = timezone.localdate()

    today_sessions = Session.objects.filter(
        started_at__date=today
    ).order_by("-started_at")

    total_minutes = (
        Session.objects.filter(is_completed=True)
        .aggregate(total=Sum("actual_minutes"))["total"]
        or 0
    )

    habits = Habit.objects.filter(is_active=True)
    done_count = HabitLog.objects.filter(date=today, status="done").count()

    # Last 14 days of focused minutes, grouped by day.
    start = today - timedelta(days=13)
    recent = (
        Session.objects.filter(
            started_at__date__gte=start,
            started_at__date__lte=today,
            is_completed=True,
        )
        .values("started_at__date")
        .annotate(minutes=Sum("actual_minutes"))
    )
    minutes_by_day = {
        row["started_at__date"]: int(row["minutes"] or 0) for row in recent
    }

    # Build an ordered list so the template can loop over it directly.
    daily = []
    for i in range(13, -1, -1):
        day = today - timedelta(days=i)
        daily.append({
            "date": day,
            "iso": day.isoformat(),
            "minutes": minutes_by_day.get(day, 0),
        })

    return render(request, "tracker/dashboard.html", {
        "today_sessions": today_sessions,
        "total_minutes": total_minutes,
        "habits": habits,
        "done_count": done_count,
        "habit_total": habits.count(),
        "daily": daily,
        "today": today,
    })


def timer(request):
    """The timer screen. The running session is fetched by the browser from the API."""
    return render(request, "tracker/timer.html")


def habits(request):
    """The habit checklist page."""
    today = timezone.localdate()
    all_habits = Habit.objects.filter(is_active=True)

    # This week's logs in ONE query, then grouped in Python.
    week_start = today - timedelta(days=today.weekday())
    logs = (
        HabitLog.objects.filter(date__gte=week_start, date__lte=today)
        .select_related("habit")
    )
    status_by_habit = {log.habit_id: log.status for log in logs}

    for habit in all_habits:
        habit.today_status = status_by_habit.get(habit.id, None)

    return render(request, "tracker/habits.html", {
        "habits": all_habits,
        "today": today,
    })


def grid(request):
    """The contribution grid page."""
    return render(request, "tracker/grid.html")


# ---------- Timer API ----------

@require_POST
def api_start_session(request):
    """Create a session and start it ticking."""
    data = json.loads(request.body or "{}")
    task_name = (data.get("task_name") or "").strip()
    if not task_name:
        return JsonResponse({"error": "task_name is required"}, status=400)

    # Only one session may run at a time - pause any that are still ticking.
    for s in Session.objects.filter(
        last_resumed_at__isnull=False, ended_at__isnull=True
    ):
        _bank_elapsed(s)
        s.save()

    session = Session.objects.create(
        task_name=task_name,
        category=data.get("category", "study"),
        planned_minutes=int(data.get("planned_minutes") or 25),
        last_resumed_at=timezone.now(),
    )
    return JsonResponse(_session_state(session), status=201)


@require_POST
def api_pause_session(request, pk):
    """Pause a running session, banking the time accrued so far."""
    session = get_object_or_404(Session, pk=pk)
    if session.is_running:
        _bank_elapsed(session)
        session.save()
    return JsonResponse(_session_state(session))


@require_POST
def api_resume_session(request, pk):
    """Resume a paused session."""
    session = get_object_or_404(Session, pk=pk)
    if session.ended_at is None and session.last_resumed_at is None:
        session.last_resumed_at = timezone.now()
        session.save()
    return JsonResponse(_session_state(session))


@require_POST
def api_finish_session(request, pk):
    """Finish a session: bank remaining time, write actual_minutes, close it."""
    session = get_object_or_404(Session, pk=pk)
    if session.is_running:
        _bank_elapsed(session)
    session.ended_at = timezone.now()
    session.actual_minutes = round(session.elapsed_seconds / 60)
    session.is_completed = True
    session.save()
    return JsonResponse(_session_state(session))


@require_GET
def api_active_session(request):
    """Return the session that is currently running (or the last open one), or null."""
    session = (
        Session.objects.filter(ended_at__isnull=True)
        .order_by("-started_at")
        .first()
    )
    if session is None:
        return JsonResponse({"session": None})
    return JsonResponse({"session": _session_state(session)})


# ---------- Habits API ----------

@require_POST
def api_set_habit_log(request):
    """Create or update a habit log for a given date."""
    data = json.loads(request.body or "{}")

    habit_id = data.get("habit_id")
    status = data.get("status")
    date_str = data.get("date")

    if habit_id is None or status not in ("done", "partial", "missed"):
        return JsonResponse(
            {"error": "habit_id and a valid status are required"}, status=400
        )

    try:
        habit = Habit.objects.get(pk=habit_id)
    except Habit.DoesNotExist:
        return JsonResponse({"error": "habit not found"}, status=404)

    if date_str:
        try:
            log_date = date.fromisoformat(date_str)
        except ValueError:
            return JsonResponse(
                {"error": "date must be YYYY-MM-DD"}, status=400
            )
    else:
        log_date = timezone.localdate()

    log, created = HabitLog.objects.update_or_create(
        habit=habit,
        date=log_date,
        defaults={"status": status},
    )

    return JsonResponse({
        "id": log.id,
        "habit_id": habit.id,
        "habit_name": habit.name,
        "date": log.date.isoformat(),
        "status": log.status,
        "created": created,
    })


@require_GET
def api_habit_history(request):
    """Return the last N days of habit statuses."""
    days = int(request.GET.get("days", 30))
    today = timezone.localdate()
    start = today - timedelta(days=days - 1)

    logs = (
        HabitLog.objects.filter(date__gte=start)
        .values("habit_id", "date", "status")
    )

    return JsonResponse({
        "habits": list(
            Habit.objects.filter(is_active=True).values("id", "name", "icon")
        ),
        "logs": [
            {
                "habit_id": row["habit_id"],
                "date": row["date"].isoformat(),
                "status": row["status"],
            }
            for row in logs
        ],
    })


# ---------- Grid API ----------

@require_GET
def api_grid_data(request):
    """Return total focused minutes per day for the last N days."""
    days = int(request.GET.get("days", 365))
    today = timezone.localdate()
    start = today - timedelta(days=days - 1)

    rows = (
        Session.objects.filter(
            started_at__date__gte=start,
            started_at__date__lte=today,
            is_completed=True,
        )
        .values("started_at__date")
        .annotate(minutes=Sum("actual_minutes"))
        .order_by("started_at__date")
    )

    return JsonResponse({
        "days": days,
        "data": [
            {
                "date": row["started_at__date"].isoformat(),
                "minutes": int(row["minutes"] or 0),
            }
            for row in rows
        ],
    })


# ---------- Helpers ----------

def _bank_elapsed(session):
    """Move time from the current run into elapsed_seconds. Does not save."""
    if session.last_resumed_at is not None:
        delta = timezone.now() - session.last_resumed_at
        session.elapsed_seconds += int(delta.total_seconds())
        session.last_resumed_at = None


def _session_state(session):
    """Serialise a session for the browser."""
    return {
        "id": session.id,
        "task_name": session.task_name,
        "category": session.category,
        "category_display": session.get_category_display(),
        "planned_minutes": session.planned_minutes,
        "actual_minutes": session.actual_minutes,
        "elapsed_seconds": session.elapsed_seconds,
        "last_resumed_at": (
            session.last_resumed_at.isoformat() if session.last_resumed_at else None
        ),
        "ended_at": session.ended_at.isoformat() if session.ended_at else None,
        "is_running": session.is_running,
        "is_completed": session.is_completed,
    }
