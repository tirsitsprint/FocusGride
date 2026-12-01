import json

from django.db.models import Sum
from django.shortcuts import get_object_or_404, render
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from .models import Habit, HabitLog, Session


# ---------- Dashboard ----------

def dashboard(request):
    today_sessions = Session.objects.all()[:10]
    total_minutes = (
        Session.objects.filter(is_completed=True)
        .aggregate(total=Sum("actual_minutes"))["total"]
        or 0
    )
    habits = Habit.objects.filter(is_active=True)
    done_count = HabitLog.objects.filter(date=timezone.localdate(), status="done").count()

    return render(request, "tracker/dashboard.html", {
        "today_sessions": today_sessions,
        "total_minutes": total_minutes,
        "habits": habits,
        "done_count": done_count,
        "habit_total": habits.count(),
    })


# ---------- Timer page ----------

def timer(request):
    """The timer screen. The running session is fetched by the browser from the API."""
    return render(request, "tracker/timer.html")


# ---------- Timer API ----------

@require_POST
def api_start_session(request):
    """Create a session and start it ticking."""
    data = json.loads(request.body or "{}")
    task_name = (data.get("task_name") or "").strip()
    if not task_name:
        return JsonResponse({"error": "task_name is required"}, status=400)

    # Only one session may run at a time — pause any that are still ticking.
    for s in Session.objects.filter(last_resumed_at__isnull=False, ended_at__isnull=True):
        _bank_elapsed(s)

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
    """Return the session that is currently running (or the last one), or null."""
    session = (
        Session.objects.filter(ended_at__isnull=True)
        .order_by("-started_at")
        .first()
    )
    if session is None:
        return JsonResponse({"session": None})
    return JsonResponse({"session": _session_state(session)})


# ---------- helpers ----------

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
        "last_resumed_at": session.last_resumed_at.isoformat() if session.last_resumed_at else None,
        "ended_at": session.ended_at.isoformat() if session.ended_at else None,
        "is_running": session.is_running,
        "is_completed": session.is_completed,
    }
