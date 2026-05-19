import random
from django.shortcuts import get_object_or_404
from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from words.models import Deck
from words.serializers import WordSerializer
from .models import WordProgress


class StudyQueueView(APIView):
    """
    GET /api/study/queue/?deck=<id>&mode=<learn|review|difficult>

    Returns an ordered list of words for the study session.

    Modes:
        learn     — new + learning words first, then known (for full pass)
        review    — all words, difficult ones shuffled in at intervals
        difficult — only difficult words (repeated 2× each)
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        deck_id = request.query_params.get("deck")
        mode    = request.query_params.get("mode", "learn")

        if not deck_id:
            return Response({"detail": "deck parameter required."}, status=400)

        deck  = get_object_or_404(Deck, pk=deck_id)
        words = list(deck.words.prefetch_related("group_words").all())

        # Get user progress for all words in this deck
        prog_map = {
            p.word_id: p.status
            for p in WordProgress.objects.filter(user=request.user, word__deck=deck)
        }

        if mode == "difficult":
            difficult_ids = [w.id for w in words if prog_map.get(w.id) == "difficult"]
            selected = [w for w in words if w.id in difficult_ids]
            # Each difficult word appears twice in the queue
            queue = selected + selected
            random.shuffle(queue)

        elif mode == "review":
            # Sort: difficult first, then learning, then new, then known
            order = {"difficult": 0, "learning": 1, "new": 2, "known": 3}
            queue = sorted(words, key=lambda w: order.get(prog_map.get(w.id, "new"), 2))

        else:  # learn
            new_and_learning = [w for w in words if prog_map.get(w.id, "new") in ("new", "learning")]
            known_and_rest   = [w for w in words if prog_map.get(w.id, "new") not in ("new", "learning")]
            # Shuffle new/learning for variety, put known at end
            random.shuffle(new_and_learning)
            queue = new_and_learning + known_and_rest

        return Response(WordSerializer(queue, many=True).data)
