from django.urls import path
from .views import (
    DeckProgressView, WordProgressListView,
    WordProgressUpdateView, BulkUpdateView, DifficultWordsView,
)
from .streak_views import StreakView, RecordSessionView

urlpatterns = [
    path("deck/<int:deck_id>/",   DeckProgressView.as_view(),      name="deck-progress"),
    path("words/",                WordProgressListView.as_view(),   name="word-progress-list"),
    path("words/<int:word_id>/",  WordProgressUpdateView.as_view(), name="word-progress-update"),
    path("bulk-update/",          BulkUpdateView.as_view(),         name="bulk-update"),
    path("difficult/",            DifficultWordsView.as_view(),     name="difficult-words"),
    # Streak
    path("streak/",               StreakView.as_view(),             name="streak"),
    path("streak/record/",        RecordSessionView.as_view(),      name="streak-record"),
]