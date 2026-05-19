from rest_framework import serializers
from .models import WordProgress


class WordProgressSerializer(serializers.ModelSerializer):
    class Meta:
        model  = WordProgress
        fields = [
            "id", "word", "status", "review_count",
            "difficulty_count", "last_reviewed", "next_review",
        ]
        read_only_fields = ["id", "review_count", "difficulty_count", "last_reviewed", "next_review"]


class BulkUpdateItemSerializer(serializers.Serializer):
    word_id = serializers.IntegerField()
    status  = serializers.ChoiceField(choices=["new", "learning", "known", "difficult"])


class BulkUpdateSerializer(serializers.Serializer):
    updates = BulkUpdateItemSerializer(many=True)


class DeckProgressSerializer(serializers.Serializer):
    deck             = serializers.IntegerField()
    total            = serializers.IntegerField()
    known            = serializers.IntegerField()
    learning         = serializers.IntegerField()
    difficult        = serializers.IntegerField()
    new              = serializers.IntegerField()
    percent_complete = serializers.FloatField()
