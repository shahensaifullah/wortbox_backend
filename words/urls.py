from django.urls import path
from .views import DeckListView, DeckDetailView, DeckWordsView

urlpatterns = [
    path("",           DeckListView.as_view(),  name="deck-list"),
    path("<int:pk>/",  DeckDetailView.as_view(), name="deck-detail"),
    path("<int:pk>/words/", DeckWordsView.as_view(), name="deck-words"),
]
