from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import models
from django.utils import timezone
from words.models import Word

User = get_user_model()


class WordProgress(models.Model):
    STATUS_CHOICES = [
        ("new",       "New"),
        ("learning",  "Learning"),
        ("known",     "Known"),
        ("difficult", "Difficult"),
    ]

    user             = models.ForeignKey(User, on_delete=models.CASCADE, related_name="progress")
    word             = models.ForeignKey(Word, on_delete=models.CASCADE, related_name="progress")
    status           = models.CharField(max_length=20, choices=STATUS_CHOICES, default="new")
    review_count     = models.PositiveIntegerField(default=0)
    difficulty_count = models.PositiveIntegerField(default=0)
    last_reviewed    = models.DateTimeField(null=True, blank=True)
    next_review      = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table      = "progress_wordprogress"
        unique_together = [("user", "word")]

    def __str__(self):
        return f"{self.user.email} — {self.word.german}: {self.status}"

    def mark(self, status: str):
        """Update status and increment counters."""
        self.status        = status
        self.review_count += 1
        self.last_reviewed = timezone.now()
        if status == "difficult":
            self.difficulty_count += 1
        # Simple spaced-repetition next_review (days from now)
        days_map = {"new": 0, "learning": 1, "difficult": 1, "known": 4}
        days = days_map.get(status, 1)
        self.next_review = timezone.now() + timezone.timedelta(days=days)
        self.save()


class StudyStreak(models.Model):
    """
    Tracks daily study activity per user.
    One record per user — updated every time they complete a study session.
    """
    user            = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="streak"
    )
    current_streak  = models.PositiveIntegerField(default=0)
    longest_streak  = models.PositiveIntegerField(default=0)
    last_study_date = models.DateField(null=True, blank=True)
    # Track each calendar day studied (list of ISO date strings)
    study_dates     = models.JSONField(default=list)
    total_sessions  = models.PositiveIntegerField(default=0)
    updated_at      = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "progress_studystreak"

    def __str__(self):
        return f"{self.user.email} — streak: {self.current_streak}"

    def record_session(self):
        """
        Call this after every completed study session.
        Increments streak if studied today or yesterday,
        resets if gap > 1 day.
        """
        from datetime import date, timedelta

        today = date.today()
        self.total_sessions += 1

        if self.last_study_date is None:
            # First ever session
            self.current_streak  = 1
            self.last_study_date = today
        elif self.last_study_date == today:
            # Already studied today — no change to streak count
            pass
        elif self.last_study_date == today - timedelta(days=1):
            # Studied yesterday — extend streak
            self.current_streak += 1
            self.last_study_date = today
        else:
            # Missed at least one day — reset
            self.current_streak  = 1
            self.last_study_date = today

        # Update longest
        if self.current_streak > self.longest_streak:
            self.longest_streak = self.current_streak

        # Track unique study dates (keep last 365)
        today_str = today.isoformat()
        if today_str not in self.study_dates:
            self.study_dates = (self.study_dates + [today_str])[-365:]

        self.save()

    @property
    def is_at_risk(self) -> bool:
        """True if user studied yesterday but not yet today (streak at risk)."""
        from datetime import date, timedelta
        if not self.last_study_date:
            return False
        return self.last_study_date == date.today() - timedelta(days=1)

    @property
    def studied_today(self) -> bool:
        from datetime import date
        return self.last_study_date == date.today()

    @property
    def milestone_reached(self) -> int:
        """Returns milestone number if current streak hits 7, 14, 30, 60, 100 etc. else 0."""
        milestones = [7, 14, 30, 60, 100, 150, 200, 365]
        if self.current_streak in milestones:
            return self.current_streak
        return 0