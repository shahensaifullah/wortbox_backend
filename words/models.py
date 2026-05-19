from django.db import models


class Deck(models.Model):
    title          = models.CharField(max_length=200)
    description    = models.TextField(blank=True)
    section_number = models.PositiveIntegerField(unique=True)
    created_at     = models.DateTimeField(auto_now_add=True)
    updated_at     = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "words_deck"
        ordering = ["section_number"]

    def __str__(self):
        return f"Section {self.section_number}: {self.title}"

    # @property
    # def word_count(self):
    #     return self.words.count()


class Word(models.Model):
    TYPE_CHOICES = [
        ("verb",      "Verb"),
        ("noun",      "Noun"),
        ("adjective", "Adjective"),
        ("adverb",    "Adverb"),
        ("phrase",    "Phrase"),
        ("other",     "Other"),
    ]
    ARTICLE_CHOICES = [
        ("der", "der (masculine)"),
        ("die", "die (feminine)"),
        ("das", "das (neuter)"),
    ]
    AUX_CHOICES = [
        ("haben", "haben"),
        ("sein",  "sein"),
    ]

    deck    = models.ForeignKey(Deck, on_delete=models.CASCADE, related_name="words")
    order   = models.PositiveIntegerField(default=0)

    # ── core ──────────────────────────────────────────────────────────────────
    german          = models.CharField(max_length=200, db_index=True)
    english         = models.CharField(max_length=300)
    bangla          = models.CharField(max_length=300)
    pronunciation_en = models.CharField(max_length=200)
    pronunciation_bn = models.CharField(max_length=200)
    word_type       = models.CharField(max_length=20, choices=TYPE_CHOICES, default="other")

    # ── noun-specific ─────────────────────────────────────────────────────────
    article = models.CharField(max_length=3, choices=ARTICLE_CHOICES, blank=True)
    plural  = models.CharField(max_length=200, blank=True)

    # ── grammatical cases (nouns) ─────────────────────────────────────────────
    # stored as plain text: e.g. "der Mann"
    nominative      = models.CharField(max_length=300, blank=True)
    accusative      = models.CharField(max_length=300, blank=True)
    dative          = models.CharField(max_length=300, blank=True)
    genitive        = models.CharField(max_length=300, blank=True)

    # example sentences for each case
    nominative_sentence = models.TextField(blank=True)
    accusative_sentence = models.TextField(blank=True)
    dative_sentence     = models.TextField(blank=True)
    genitive_sentence   = models.TextField(blank=True)

    # ── conjugation (verbs) ───────────────────────────────────────────────────
    # present tense — each person stored separately for clarity
    conj_ich        = models.CharField(max_length=100, blank=True)
    conj_du         = models.CharField(max_length=100, blank=True)
    conj_er         = models.CharField(max_length=100, blank=True)   # er/sie/es
    conj_wir        = models.CharField(max_length=100, blank=True)
    conj_ihr        = models.CharField(max_length=100, blank=True)
    conj_sie        = models.CharField(max_length=100, blank=True)   # sie/Sie
    past_participle = models.CharField(max_length=200, blank=True)
    auxiliary       = models.CharField(max_length=10, choices=AUX_CHOICES, blank=True)

    # ── example sentences by tense ────────────────────────────────────────────
    sentence_present_simple  = models.TextField(blank=True)
    sentence_present_perfect = models.TextField(blank=True)
    sentence_past_perfect    = models.TextField(blank=True)
    sentence_future          = models.TextField(blank=True)
    sentence_future_perfect  = models.TextField(blank=True)

    # ── metadata ──────────────────────────────────────────────────────────────
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "words_word"
        ordering = ["deck", "order"]
        # Prevent exact duplicates within a deck
        unique_together = [("deck", "german")]

    def __str__(self):
        return f"{self.german} ({self.deck})"


class GroupWord(models.Model):
    """Useful phrases/collocations linked to a word."""
    word            = models.ForeignKey(Word, on_delete=models.CASCADE, related_name="group_words")
    phrase          = models.CharField(max_length=300)
    english         = models.CharField(max_length=300)
    bangla          = models.CharField(max_length=300)
    pronunciation_en = models.CharField(max_length=200, blank=True)
    pronunciation_bn = models.CharField(max_length=200, blank=True)
    example         = models.TextField(blank=True)
    order           = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = "words_groupword"
        ordering = ["order"]

    def __str__(self):
        return f"{self.phrase} → {self.english}"
