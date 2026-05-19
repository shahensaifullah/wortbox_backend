from rest_framework import serializers
from .models import Deck, Word, GroupWord


class GroupWordSerializer(serializers.ModelSerializer):
    class Meta:
        model  = GroupWord
        fields = [
            "id", "phrase", "english", "bangla",
            "pronunciation_en", "pronunciation_bn", "example",
        ]


class WordSerializer(serializers.ModelSerializer):
    group_words = GroupWordSerializer(many=True, read_only=True)

    # ── computed nested objects for frontend convenience ──────────────────────
    cases          = serializers.SerializerMethodField()
    case_sentences = serializers.SerializerMethodField()
    conjugation    = serializers.SerializerMethodField()
    sentences      = serializers.SerializerMethodField()

    class Meta:
        model  = Word
        fields = [
            "id", "deck", "order",
            "german", "english", "bangla",
            "pronunciation_en", "pronunciation_bn",
            "word_type", "article", "plural",
            # nested computed
            "cases", "case_sentences",
            "conjugation", "sentences",
            "group_words",
        ]

    def get_cases(self, obj):
        if not any([obj.nominative, obj.accusative, obj.dative, obj.genitive]):
            return None
        return {
            "nominative": obj.nominative,
            "accusative": obj.accusative,
            "dative":     obj.dative,
            "genitive":   obj.genitive,
        }

    def get_case_sentences(self, obj):
        if not any([obj.nominative_sentence, obj.accusative_sentence,
                    obj.dative_sentence,     obj.genitive_sentence]):
            return None
        return {
            "nominative": obj.nominative_sentence,
            "accusative": obj.accusative_sentence,
            "dative":     obj.dative_sentence,
            "genitive":   obj.genitive_sentence,
        }

    def get_conjugation(self, obj):
        if not obj.conj_ich:
            return None
        return {
            "present": {
                "ich":        obj.conj_ich,
                "du":         obj.conj_du,
                "er/sie/es":  obj.conj_er,
                "wir":        obj.conj_wir,
                "ihr":        obj.conj_ihr,
                "sie/Sie":    obj.conj_sie,
            },
            "past_participle": obj.past_participle,
            "auxiliary":       obj.auxiliary,
        }

    def get_sentences(self, obj):
        return {
            "present_simple":  obj.sentence_present_simple,
            "present_perfect": obj.sentence_present_perfect,
            "past_perfect":    obj.sentence_past_perfect,
            "future":          obj.sentence_future,
            "future_perfect":  obj.sentence_future_perfect,
        }


class DeckListSerializer(serializers.ModelSerializer):
    word_count = serializers.IntegerField(read_only=True)

    class Meta:
        model  = Deck
        fields = ["id", "title", "description", "section_number", "word_count"]


class DeckDetailSerializer(serializers.ModelSerializer):
    words      = WordSerializer(many=True, read_only=True)
    word_count = serializers.IntegerField(read_only=True)

    class Meta:
        model  = Deck
        fields = ["id", "title", "description", "section_number", "word_count", "words"]
