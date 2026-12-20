# EduPath

Helps students find courses and careers from their level, stream, percentage and interests.

## Run it
```
pip install fastapi uvicorn
python prepare_data.py        # builds edupath.db from the CSV (run once)
uvicorn app:app --reload      # starts the app
```
Open http://127.0.0.1:8000 for the website and http://127.0.0.1:8000/docs for the API page.

## How it works
- `prepare_data.py`: cleans the 23 messy stream values into 4 streams, tags each pathway with interests, and writes 3 SQLite tables (`pathways`, `pathway_streams`, `pathway_interests`).
- `recommender.py`: one SQL query joins those tables, filters by level and stream, counts matched interests and ranks results. Percentage only adds a soft note.
- `app.py`: FastAPI exposes `GET /api/interests` and `POST /api/recommend`, and serves the website.
- `static/index.html`: the form and result cards, calling the API with `fetch`.

## Known limits
- Dataset is mostly 12th-standard rows (125 of 146); degree and PG lists are short.
- Percentage thresholds in `recommender.py` are placeholders. Replace them with real cutoffs.
- Interest tags come from keyword matching, so a few matches can be off. Improve the keyword lists in `prepare_data.py`.
