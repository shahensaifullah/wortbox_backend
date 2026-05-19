from django.urls import path
from .study_views import StudyQueueView

urlpatterns = [
    path("queue/", StudyQueueView.as_view(), name="study-queue"),
]
