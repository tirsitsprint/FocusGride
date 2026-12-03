from django.urls import path

from . import views
from . import views_grid
from . import views_todo

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("timer/", views.timer, name="timer"),
    path("habits/", views.habits, name="habits"),
    path("grid/", views.grid, name="grid"),

    # Tracker sub-pages
    path("habits-grid/", views_grid.habits_grid, name="habits_grid"),
    path("todo/", views_todo.todo, name="todo"),
    path("todo-grid/", views_grid.todo_grid, name="todo_grid"),

    # Timer API
    path("api/session/start", views.api_start_session, name="api_start_session"),
    path("api/session/<int:pk>/pause", views.api_pause_session, name="api_pause_session"),
    path("api/session/<int:pk>/resume", views.api_resume_session, name="api_resume_session"),
    path("api/session/<int:pk>/finish", views.api_finish_session, name="api_finish_session"),
    path("api/session/active", views.api_active_session, name="api_active_session"),

    # Habits API
    path("api/habits/log", views.api_set_habit_log, name="api_set_habit_log"),
    path("api/habits/history", views.api_habit_history, name="api_habit_history"),

    # To-do API
    path("api/todo/add", views_todo.api_add_todo, name="api_todo_add"),
    path("api/todo/toggle", views_todo.api_toggle_todo, name="api_todo_toggle"),
    path("api/todo/delete", views_todo.api_delete_todo, name="api_todo_delete"),

    # Grid API
    path("api/grid", views_grid.api_grid_data, name="api_grid_data"),
]
