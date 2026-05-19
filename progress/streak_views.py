from datetime import date, timedelta
from django.shortcuts import get_object_or_404
from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import StudyStreak


class StreakView(APIView):
    """
    GET  /api/progress/streak/        — get current streak data
    POST /api/progress/streak/record/ — record a completed session
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        streak, _ = StudyStreak.objects.get_or_create(user=request.user)
        return Response(self._serialize(streak))

    def _serialize(self, streak: StudyStreak) -> dict:
        today       = date.today()
        week_start  = today - timedelta(days=6)   # last 7 days including today
        week_dates  = [(week_start + timedelta(days=i)).isoformat() for i in range(7)]
        studied_set = set(streak.study_dates)

        return {
            "current_streak":  streak.current_streak,
            "longest_streak":  streak.longest_streak,
            "total_sessions":  streak.total_sessions,
            "last_study_date": streak.last_study_date.isoformat() if streak.last_study_date else None,
            "studied_today":   streak.studied_today,
            "is_at_risk":      streak.is_at_risk,
            "milestone":       streak.milestone_reached,
            # Which days in the last 7 were studied (for the weekly heatmap)
            "week": [
                {
                    "date":    d,
                    "studied": d in studied_set,
                    "is_today": d == today.isoformat(),
                }
                for d in week_dates
            ],
        }


class RecordSessionView(APIView):
    """POST /api/progress/streak/record/ — call after every study/difficult session."""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        streak, _ = StudyStreak.objects.get_or_create(user=request.user)
        streak.record_session()

        # Return updated data + whether a milestone was just hit
        data = {
            "current_streak":  streak.current_streak,
            "longest_streak":  streak.longest_streak,
            "total_sessions":  streak.total_sessions,
            "studied_today":   streak.studied_today,
            "milestone":       streak.milestone_reached,
            "is_at_risk":      streak.is_at_risk,
        }
        return Response(data)