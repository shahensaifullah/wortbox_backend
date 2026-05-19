from django.db.models import Count
from rest_framework import generics, permissions
from .models import Deck, Word
from .serializers import DeckListSerializer, DeckDetailSerializer, WordSerializer


class DeckListView(generics.ListAPIView):
    """GET /api/decks/ — list all decks with word counts. No pagination."""
    permission_classes = [permissions.IsAuthenticated]
    serializer_class   = DeckListSerializer
    pagination_class   = None   # plain array, never { count, results }

    def get_queryset(self):
        return Deck.objects.annotate(word_count=Count("words")).order_by("section_number")


class DeckDetailView(generics.RetrieveAPIView):
    """GET /api/decks/<id>/ — deck info only."""
    permission_classes = [permissions.IsAuthenticated]
    serializer_class   = DeckListSerializer

    def get_queryset(self):
        return Deck.objects.annotate(word_count=Count("words"))


class DeckWordsView(generics.RetrieveAPIView):
    """GET /api/decks/<id>/words/ — deck + all words (used by study/review pages)."""
    permission_classes = [permissions.IsAuthenticated]
    serializer_class   = DeckDetailSerializer

    def get_queryset(self):
        return Deck.objects.annotate(word_count=Count("words")).prefetch_related(
            "words", "words__group_words"
        )