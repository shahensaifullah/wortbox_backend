"""
Management command: import_words
================================

Imports/updates German vocabulary words from a JSON file into the database.

Usage:
    python manage.py import_words path/to/german_words.json
    python manage.py import_words path/to/german_words.json --dry-run
    python manage.py import_words path/to/german_words.json --update-existing

Logic:
    - If a word (matched by german text + deck section_number) does NOT exist → CREATE
    - If it DOES exist and --update-existing is passed → UPDATE all fields
    - If it DOES exist and no flag → SKIP (safe default)

JSON format expected:
    {
      "sections": [
        {
          "section_number": 1,
          "title": "Everyday Basics",
          "description": "Common words for daily life",
          "words": [
            {
              "german": "arbeiten",
              "english": "to work",
              "bangla": "কাজ করা",
              "pronunciation_en": "AR-by-ten",
              "pronunciation_bn": "আর-বাই-টেন",
              "type": "verb",
              "article": "",
              "plural": "",
              "conjugation": {
                "present": {
                  "ich": "arbeite", "du": "arbeitest", "er/sie/es": "arbeitet",
                  "wir": "arbeiten", "ihr": "arbeitet", "sie/Sie": "arbeiten"
                },
                "past_participle": "gearbeitet",
                "auxiliary": "haben"
              },
              "cases": null,
              "case_sentences": null,
              "sentences": {
                "present_simple":  "Ich arbeite heute im Café.",
                "present_perfect": "Ich habe heute im Café gearbeitet.",
                "past_perfect":    "Ich hatte dort gearbeitet.",
                "future":          "Ich werde morgen arbeiten.",
                "future_perfect":  "Ich werde es erledigt haben."
              },
              "group_words": [
                {
                  "phrase": "Vollzeit arbeiten",
                  "english": "to work full-time",
                  "bangla": "পূর্ণকালীন কাজ করা",
                  "pronunciation_en": "FOLL-tsait AR-by-ten",
                  "pronunciation_bn": "ফোল-সাইট আর-বাই-টেন",
                  "example": "Ich arbeite Vollzeit als Entwickler."
                }
              ]
            }
          ]
        }
      ]
    }
"""

import json
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from words.models import Deck, Word, GroupWord


class Command(BaseCommand):
    help = "Import / upsert German words from a JSON file."

    def add_arguments(self, parser):
        parser.add_argument(
            "json_file",
            type=str,
            help="Path to the JSON word file.",
        )
        parser.add_argument(
            "--update-existing",
            action="store_true",
            default=False,
            help="If set, overwrite existing words with data from the JSON. Default: skip existing.",
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            default=False,
            help="Simulate the import without writing to the database.",
        )

    def handle(self, *args, **options):
        json_path = Path(options["json_file"])
        if not json_path.exists():
            raise CommandError(f"File not found: {json_path}")

        try:
            with open(json_path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except json.JSONDecodeError as exc:
            raise CommandError(f"Invalid JSON: {exc}")

        sections = data.get("sections", [])
        if not sections:
            raise CommandError("No 'sections' key found in JSON.")

        dry_run         = options["dry_run"]
        update_existing = options["update_existing"]

        # Counters
        decks_created   = 0
        decks_updated   = 0
        words_created   = 0
        words_updated   = 0
        words_skipped   = 0
        phrases_created = 0
        phrases_updated = 0
        errors          = []

        self.stdout.write(self.style.MIGRATE_HEADING(
            f"\n{'[DRY RUN] ' if dry_run else ''}Importing from: {json_path.name}"
        ))
        self.stdout.write(f"  Sections found : {len(sections)}")
        self.stdout.write(f"  Update existing: {update_existing}")
        self.stdout.write(f"  Dry run        : {dry_run}\n")

        with transaction.atomic():
            for sec in sections:
                sec_num = sec.get("section_number")
                title   = sec.get("title", f"Section {sec_num}")
                desc    = sec.get("description", "")
                words   = sec.get("words", [])

                if sec_num is None:
                    errors.append("Section missing 'section_number' — skipped.")
                    continue

                # ── Deck upsert ───────────────────────────────────────────────
                if not dry_run:
                    deck, deck_created = Deck.objects.update_or_create(
                        section_number=sec_num,
                        defaults={"title": title, "description": desc},
                    )
                    if deck_created:
                        decks_created += 1
                        self.stdout.write(
                            self.style.SUCCESS(f"  ✅  Created deck: Section {sec_num} — {title}")
                        )
                    else:
                        decks_updated += 1
                        self.stdout.write(
                            f"  ✏️   Updated deck: Section {sec_num} — {title}"
                        )
                else:
                    self.stdout.write(
                        self.style.WARNING(f"  [DRY] Deck: Section {sec_num} — {title}")
                    )
                    deck = None  # not created in dry run

                # ── Words ─────────────────────────────────────────────────────
                for word_order, wd in enumerate(words):
                    german = (wd.get("german") or "").strip()
                    if not german:
                        errors.append(f"Section {sec_num}: word missing 'german' field — skipped.")
                        continue

                    word_fields = self._build_word_fields(wd, word_order)

                    if dry_run:
                        self.stdout.write(
                            f"    [DRY] Word: {german} → {wd.get('english', '')}"
                        )
                        words_created += 1  # count as "would create"
                        continue

                    # Check existence by (deck, german) — unique_together
                    existing = Word.objects.filter(deck=deck, german=german).first()

                    if existing is None:
                        # CREATE
                        word = Word.objects.create(deck=deck, german=german, **word_fields)
                        self._upsert_group_words(word, wd.get("group_words", []),
                                                 phrases_created, phrases_updated,
                                                 update_existing=True)
                        words_created += 1
                        self.stdout.write(
                            self.style.SUCCESS(f"    ✅  Created: {german}")
                        )
                    elif update_existing:
                        # UPDATE
                        for field, value in word_fields.items():
                            setattr(existing, field, value)
                        existing.save()
                        # Re-sync group words
                        counts = self._upsert_group_words(
                            existing, wd.get("group_words", []),
                            phrases_created, phrases_updated,
                            update_existing=True
                        )
                        phrases_created += counts[0]
                        phrases_updated += counts[1]
                        words_updated   += 1
                        self.stdout.write(
                            f"    ✏️   Updated: {german}"
                        )
                    else:
                        # SKIP
                        words_skipped += 1
                        self.stdout.write(
                            self.style.WARNING(f"    ⏭️   Skipped (exists): {german}")
                        )

            if dry_run:
                # Roll back everything — dry run should not persist
                transaction.set_rollback(True)

        # ── Summary ───────────────────────────────────────────────────────────
        self.stdout.write("\n" + "─" * 50)
        self.stdout.write(self.style.MIGRATE_HEADING("Import summary"))
        self.stdout.write(f"  Decks    created : {decks_created}")
        self.stdout.write(f"  Decks    updated : {decks_updated}")
        self.stdout.write(f"  Words    created : {words_created}")
        self.stdout.write(f"  Words    updated : {words_updated}")
        self.stdout.write(f"  Words    skipped : {words_skipped}")
        self.stdout.write(f"  Phrases  created : {phrases_created}")
        self.stdout.write(f"  Phrases  updated : {phrases_updated}")

        if errors:
            self.stdout.write(self.style.ERROR(f"\n  ⚠️  {len(errors)} warning(s):"))
            for e in errors:
                self.stdout.write(self.style.WARNING(f"     • {e}"))

        if dry_run:
            self.stdout.write(self.style.WARNING("\n  [DRY RUN] — no changes written to database.\n"))
        else:
            self.stdout.write(self.style.SUCCESS("\n  ✅  Import complete.\n"))

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _build_word_fields(self, wd: dict, order: int) -> dict:
        """Map JSON keys → Django model field names."""
        conj = wd.get("conjugation") or {}
        pres = conj.get("present") or {}

        cases     = wd.get("cases") or {}
        case_sent = wd.get("case_sentences") or {}
        sents     = wd.get("sentences") or {}

        return {
            "order":            order,
            "english":          wd.get("english", ""),
            "bangla":           wd.get("bangla", ""),
            "pronunciation_en": wd.get("pronunciation_en", ""),
            "pronunciation_bn": wd.get("pronunciation_bn", ""),
            "word_type":        wd.get("type", wd.get("word_type", "other")),
            "article":          wd.get("article", ""),
            "plural":           wd.get("plural", ""),

            # Cases
            "nominative":           cases.get("nominative", ""),
            "accusative":           cases.get("accusative", ""),
            "dative":               cases.get("dative", ""),
            "genitive":             cases.get("genitive", ""),
            "nominative_sentence":  case_sent.get("nominative", ""),
            "accusative_sentence":  case_sent.get("accusative", ""),
            "dative_sentence":      case_sent.get("dative", ""),
            "genitive_sentence":    case_sent.get("genitive", ""),

            # Conjugation
            "conj_ich":         pres.get("ich", ""),
            "conj_du":          pres.get("du", ""),
            "conj_er":          pres.get("er/sie/es", ""),
            "conj_wir":         pres.get("wir", ""),
            "conj_ihr":         pres.get("ihr", ""),
            "conj_sie":         pres.get("sie/Sie", ""),
            "past_participle":  conj.get("past_participle", ""),
            "auxiliary":        conj.get("auxiliary", ""),

            # Sentences
            "sentence_present_simple":  sents.get("present_simple",  ""),
            "sentence_present_perfect": sents.get("present_perfect", ""),
            "sentence_past_perfect":    sents.get("past_perfect",    ""),
            "sentence_future":          sents.get("future",          ""),
            "sentence_future_perfect":  sents.get("future_perfect",  ""),
        }

    def _upsert_group_words(
        self, word: Word, group_data: list,
        phrases_created: int, phrases_updated: int,
        update_existing: bool = False
    ) -> tuple[int, int]:
        """Upsert group words for a word. Returns (created, updated) counts."""
        created = 0
        updated = 0
        existing_phrases = {gw.phrase: gw for gw in word.group_words.all()}

        for i, gw in enumerate(group_data):
            phrase = (gw.get("phrase") or "").strip()
            if not phrase:
                continue

            fields = {
                "english":          gw.get("english", ""),
                "bangla":           gw.get("bangla", ""),
                "pronunciation_en": gw.get("pronunciation_en", ""),
                "pronunciation_bn": gw.get("pronunciation_bn", ""),
                "example":          gw.get("example", ""),
                "order":            i,
            }

            if phrase not in existing_phrases:
                GroupWord.objects.create(word=word, phrase=phrase, **fields)
                created += 1
            elif update_existing:
                gw_obj = existing_phrases[phrase]
                for k, v in fields.items():
                    setattr(gw_obj, k, v)
                gw_obj.save()
                updated += 1

        return created, updated
