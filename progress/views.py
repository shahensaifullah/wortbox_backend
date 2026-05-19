from django.shortcuts import get_object_or_404
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from words.models import Deck, Word
from words.serializers import WordSerializer
from .models import WordProgress, StudyStreak
from .serializers import WordProgressSerializer, BulkUpdateSerializer


class DeckProgressView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, deck_id):
        deck  = get_object_or_404(Deck, pk=deck_id)
        words = deck.words.all()
        total = words.count()
        progress_qs = WordProgress.objects.filter(
            user=request.user, word__deck=deck
        ).values("word_id", "status")
        status_map = {p["word_id"]: p["status"] for p in progress_qs}
        known     = sum(1 for s in status_map.values() if s == "known")
        learning  = sum(1 for s in status_map.values() if s == "learning")
        difficult = sum(1 for s in status_map.values() if s == "difficult")
        new_count = total - len(status_map)
        pct = round((known / total * 100), 1) if total else 0
        return Response({
            "deck": deck.id, "total": total,
            "known": known, "learning": learning,
            "difficult": difficult, "new": new_count,
            "percent_complete": pct,
        })


class WordProgressListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        deck_id = request.query_params.get("deck")
        qs = WordProgress.objects.filter(user=request.user)
        if deck_id:
            qs = qs.filter(word__deck_id=deck_id)
        return Response(WordProgressSerializer(qs, many=True).data)


class WordProgressUpdateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def patch(self, request, word_id):
        word = get_object_or_404(Word, pk=word_id)
        status_val = request.data.get("status")
        if status_val not in ["new", "learning", "known", "difficult"]:
            return Response({"detail": "Invalid status."}, status=status.HTTP_400_BAD_REQUEST)
        prog, _ = WordProgress.objects.get_or_create(user=request.user, word=word)
        prog.mark(status_val)
        return Response(WordProgressSerializer(prog).data)


class BulkUpdateView(APIView):
    """
    POST /api/progress/bulk-update/
    Saves session results AND records a streak automatically.
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = BulkUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        updated = []
        for item in serializer.validated_data["updates"]:
            word = get_object_or_404(Word, pk=item["word_id"])
            prog, _ = WordProgress.objects.get_or_create(user=request.user, word=word)
            prog.mark(item["status"])
            updated.append(prog.word_id)

        # Auto-record streak on every bulk save
        streak, _ = StudyStreak.objects.get_or_create(user=request.user)
        streak.record_session()

        return Response({
            "updated":         updated,
            "count":           len(updated),
            "current_streak":  streak.current_streak,
            "milestone":       streak.milestone_reached,
            "studied_today":   streak.studied_today,
        })


class DifficultWordsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        word_ids = WordProgress.objects.filter(
            user=request.user, status="difficult"
        ).values_list("word_id", flat=True)
        words = Word.objects.filter(id__in=word_ids).prefetch_related("group_words")
        return Response(WordSerializer(words, many=True).data)