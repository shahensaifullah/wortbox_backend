from django.contrib import admin
from .models import Deck, Word, GroupWord


class GroupWordInline(admin.TabularInline):
    model  = GroupWord
    extra  = 1
    fields = ["phrase", "english", "bangla", "pronunciation_en", "pronunciation_bn", "example", "order"]


@admin.register(Deck)
class DeckAdmin(admin.ModelAdmin):
    list_display  = ["section_number", "title", "word_count", "created_at"]
    ordering      = ["section_number"]
    search_fields = ["title"]

    def word_count(self, obj):
        return obj.words.count()
    word_count.short_description = "Words"


@admin.register(Word)
class WordAdmin(admin.ModelAdmin):
    list_display   = ["german", "english", "word_type", "article", "deck", "order"]
    list_filter    = ["word_type", "deck", "article"]
    search_fields  = ["german", "english", "bangla"]
    ordering       = ["deck__section_number", "order"]
    inlines        = [GroupWordInline]
    fieldsets = (
        ("Core", {
            "fields": ("deck", "order", "german", "english", "bangla",
                       "pronunciation_en", "pronunciation_bn", "word_type")
        }),
        ("Noun — Article & Cases", {
            "classes": ("collapse",),
            "fields": (
                "article", "plural",
                "nominative", "nominative_sentence",
                "accusative", "accusative_sentence",
                "dative",     "dative_sentence",
                "genitive",   "genitive_sentence",
            ),
        }),
        ("Verb — Conjugation", {
            "classes": ("collapse",),
            "fields": (
                "conj_ich", "conj_du", "conj_er",
                "conj_wir", "conj_ihr", "conj_sie",
                "past_participle", "auxiliary",
            ),
        }),
        ("Sentences", {
            "classes": ("collapse",),
            "fields": (
                "sentence_present_simple",
                "sentence_present_perfect",
                "sentence_past_perfect",
                "sentence_future",
                "sentence_future_perfect",
            ),
        }),
    )
