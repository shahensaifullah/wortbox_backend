# Wortbox — Django Backend

## Quick start

```bash
# 1. Start PostgreSQL
docker compose up -d

# 2. Create virtualenv and install
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 3. Run migrations
python manage.py migrate

# 4. Create admin user
python manage.py createsuperuser

# 5. Import words
python manage.py import_words scripts/german_words.json

# 6. Start the server
python manage.py runserver
```

---

## Importing words

### First-time import
```bash
python manage.py import_words scripts/german_words.json
```

### Preview without saving (dry run)
```bash
python manage.py import_words scripts/german_words.json --dry-run
```

### Add new sections (safe — skips existing words)
```bash
python manage.py import_words scripts/section_3.json
```

### Update existing words with new data
```bash
python manage.py import_words scripts/german_words.json --update-existing
```

### Import multiple files at once
```bash
for f in scripts/*.json; do python manage.py import_words "$f"; done
```

---

## JSON format for new word files

Create any `.json` file with this structure and run `import_words` on it:

```json
{
  "sections": [
    {
      "section_number": 3,
      "title": "Café & Service",
      "description": "Words for working in a café or restaurant.",
      "words": [
        {
          "german": "der Kaffee",
          "english": "the coffee",
          "bangla": "কফি",
          "pronunciation_en": "dair KAF-fay",
          "pronunciation_bn": "দার কাফ-ফে",
          "type": "noun",
          "article": "der",
          "plural": "die Kaffees",
          "conjugation": null,
          "cases": {
            "nominative": "der Kaffee",
            "accusative": "den Kaffee",
            "dative":     "dem Kaffee",
            "genitive":   "des Kaffees"
          },
          "case_sentences": {
            "nominative": "Der Kaffee ist fertig. (The coffee is ready.)",
            "accusative": "Ich trinke den Kaffee. (I drink the coffee.)",
            "dative":     "Mit dem Kaffee wache ich auf. (With the coffee I wake up.)",
            "genitive":   "Der Geruch des Kaffees ist wunderbar. (The smell of the coffee is wonderful.)"
          },
          "sentences": {
            "present_simple":  "Ich trinke jeden Morgen Kaffee. (I drink coffee every morning.)",
            "present_perfect": "Ich habe schon zwei Kaffees getrunken. (I have already drunk two coffees.)",
            "past_perfect":    "Er hatte Kaffee getrunken, bevor er anfing. (He had drunk coffee before he started.)",
            "future":          "Ich werde einen Kaffee bestellen. (I will order a coffee.)",
            "future_perfect":  "Ich werde ihn bis 9 Uhr getrunken haben. (I will have drunk it by 9 o'clock.)"
          },
          "group_words": [
            {
              "phrase": "einen Kaffee bestellen",
              "english": "to order a coffee",
              "bangla": "এক কাপ কফি অর্ডার করা",
              "pronunciation_en": "AI-nen KAF-fay beh-SHTEL-en",
              "pronunciation_bn": "আই-নেন কাফ-ফে বে-শটেল-এন",
              "example": "Darf ich einen Kaffee bestellen? (May I order a coffee?)"
            }
          ]
        }
      ]
    }
  ]
}
```

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register/` | Register new user |
| POST | `/api/auth/token/` | Login → get JWT |
| POST | `/api/auth/token/refresh/` | Refresh access token |
| GET  | `/api/auth/me/` | Get current user |
| POST | `/api/auth/logout/` | Blacklist refresh token |
| GET  | `/api/decks/` | List all decks |
| GET  | `/api/decks/<id>/` | Deck detail |
| GET  | `/api/decks/<id>/words/` | Deck + all words |
| GET  | `/api/progress/deck/<id>/` | Deck progress summary |
| GET  | `/api/progress/words/?deck=<id>` | Per-word progress |
| PATCH| `/api/progress/words/<word_id>/` | Update word status |
| POST | `/api/progress/bulk-update/` | Save full session |
| GET  | `/api/progress/difficult/` | All difficult words |
| GET  | `/api/study/queue/?deck=<id>&mode=<learn\|review\|difficult>` | Smart study queue |

---

## Admin panel

Visit `http://localhost:8000/admin/` — you can manage everything from there including words, decks, and user progress.
