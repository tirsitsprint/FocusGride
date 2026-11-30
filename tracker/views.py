from django.db.models import Sum
from django.shortcuts import render
from django.utils import timezone
from .models import Habit, HabitLog, Session


def dashboard(request):
    today = timezone.localdate()
    today_sessions = Session.objects.all()[:10]
    total_minutes = (
        Session.objects.filter(is_completed=True)
        .aggregate(total=Sum("actual_minutes"))["total"] or 0
    )
    habits = Habit.objects.filter(is_active=True)
    done_count = HabitLog.objects.filter(date=today, status="done").count()

    return render(request, "tracker/dashboard.html", {
        "today_sessions": today_sessions,
        "total_minutes": total_minutes,
        "habits": habits,
        "done_count": done_count,
        "habit_total": habits.count(),
    })
