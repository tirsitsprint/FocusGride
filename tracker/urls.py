from django.urls import path

from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("timer/", views.timer, name="timer"),

    # Timer API
    path("api/session/start", views.api_start_session, name="api_start_session"),
    path("api/session/<int:pk>/pause", views.api_pause_session, name="api_pause_session"),
    path("api/session/<int:pk>/resume", views.api_resume_session, name="api_resume_session"),
    path("api/session/<int:pk>/finish", views.api_finish_session, name="api_finish_session"),
    path("api/session/active", views.api_active_session, name="api_active_session"),
]
