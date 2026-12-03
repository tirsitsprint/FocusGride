import json
from django.http import JsonResponse
from django.shortcuts import render
from django.utils import timezone
from django.views.decorators.http import require_POST


def todo(request):
    """The to-do list page for today."""
    from .models import Todo
    today = timezone.localdate()
    items = Todo.objects.filter(date=today)
    done = items.filter(completed=True).count()
    return render(request, "tracker/todo.html", {
        "items": items,
        "today": today,
        "done": done,
        "total": items.count(),
    })


@require_POST
def api_add_todo(request):
    from .models import Todo
    data = json.loads(request.body or "{}")
    title = (data.get("title") or "").strip()
    if not title:
        return JsonResponse({"error": "Title is required."}, status=400)
    Todo.objects.create(title=title, date=timezone.localdate())
    return JsonResponse({"ok": True})


@require_POST
def api_toggle_todo(request):
    from .models import Todo
    data = json.loads(request.body or "{}")
    item = Todo.objects.filter(id=data.get("id")).first()
    if not item:
        return JsonResponse({"error": "Not found."}, status=404)
    item.completed = not item.completed
    item.save(update_fields=["completed"])
    return JsonResponse({"ok": True, "completed": item.completed})


@require_POST
def api_delete_todo(request):
    from .models import Todo
    data = json.loads(request.body or "{}")
    Todo.objects.filter(id=data.get("id")).delete()
    return JsonResponse({"ok": True})
