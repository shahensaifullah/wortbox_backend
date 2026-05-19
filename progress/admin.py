from django.contrib import admin
from .models import WordProgress


@admin.register(WordProgress)
class WordProgressAdmin(admin.ModelAdmin):
    list_display  = ["user", "word", "status", "review_count", "difficulty_count", "last_reviewed"]
    list_filter   = ["status"]
    search_fields = ["user__email", "word__german"]
    ordering      = ["-last_reviewed"]
