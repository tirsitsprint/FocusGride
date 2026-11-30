from django.contrib import admin
from .models import Habit, HabitLog, Session


@admin.register(Session)
class SessionAdmin(admin.ModelAdmin):
    list_display = ("task_name", "category", "actual_minutes", "is_completed", "started_at")
    list_filter = ("category", "is_completed")
    search_fields = ("task_name", "notes")


@admin.register(Habit)
class HabitAdmin(admin.ModelAdmin):
    list_display = ("name", "icon", "is_active", "order")
    list_editable = ("is_active", "order")


@admin.register(HabitLog)
class HabitLogAdmin(admin.ModelAdmin):
    list_display = ("habit", "date", "status", "note")
    list_filter = ("status", "date")
