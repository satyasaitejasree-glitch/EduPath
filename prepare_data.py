"""Step 1: clean the CSV and load it into a SQLite database (edupath.db).

Run once:  python prepare_data.py
"""
import csv
import re
import sqlite3

CSV_FILE = "edupath_dataset.csv"
DB_FILE = "edupath.db"

ALL_STREAMS = ["MPC", "BiPC", "Commerce", "Humanities"]

# The raw `stream` column has 23 messy values like "MPC / Any" or "Science".
# We turn each one into a LIST of the 4 real streams a student can pick.
STREAM_WORDS = {
    "mpc": ["MPC"],
    "bipc": ["BiPC"],
    "science": ["MPC", "BiPC"],
    "life sciences": ["BiPC"],
    "engineering": ["MPC"],
    "technology": ["MPC"],
    "mec": ["Commerce"],
    "cec": ["Commerce"],
    "commerce": ["Commerce"],
    "humanities": ["Humanities"],
    "social sciences": ["Humanities"],
}


def parse_streams(text):
    """'MPC / BiPC' -> ['MPC', 'BiPC'];  'Any' -> all four streams."""
    t = text.lower()
    if "any" in t:
        return ALL_STREAMS[:]
    found = set()
    for part in (p.strip() for p in t.split("/")):
        found.update(STREAM_WORDS.get(part, []))
    return sorted(found)


# Interest tags: each tag is a list of keywords searched in the row's text.
# Short keywords (3 letters or less) must match a whole word, so "ai" does not
# match "retail". Longer ones match the start of a word ("program" -> "programming").
INTEREST_TAGS = {
    "Technology & coding": ["programming", "software", "computer", "it", "cyber", "cloud", "networks", "ai", "machine learning", "technology"],
    "Data & maths": ["data", "statistics", "mathematics", "analytics"],
    "Biology & health": ["biology", "healthcare", "patient", "medical", "nursing", "nutrition", "rehabilitation", "eye care", "diagnostics"],
    "Science research": ["research", "laboratory", "physics", "chemistry", "biotechnology"],
    "Business & management": ["business", "management", "entrepreneurship", "marketing", "retail", "logistics", "leadership"],
    "Finance & accounts": ["finance", "accounting", "banking", "taxation", "economics", "commerce"],
    "Law & policy": ["law", "legal", "policy", "politics", "justice"],
    "Design & arts": ["design", "creativity", "fine arts", "animation", "fashion", "visual", "architecture", "spatial", "interior"],
    "Media & writing": ["journalism", "media", "film", "writing", "literature", "english", "communication", "advertising", "storytelling"],
    "Teaching": ["teaching", "education"],
    "Defence & aviation": ["defence", "army", "navy", "air force", "aviation", "flying", "armed forces"],
    "Travel & hospitality": ["hotel", "hospitality", "tourism", "travel", "culinary", "food service", "cooking"],
    "Farming & environment": ["agriculture", "plants", "forest", "environment", "ecology", "fisheries", "dairy", "livestock", "conservation", "animals"],
    "Engineering & machines": ["engineering", "machines", "electronics", "electrical", "construction", "manufacturing", "ships", "ocean"],
    "People & society": ["society", "psychology", "social work", "community", "human behaviour", "philosophy", "history", "geography", "culture"],
}


def keyword_hit(keyword, text):
    pattern = rf"\b{re.escape(keyword)}\b" if len(keyword) <= 3 else rf"\b{re.escape(keyword)}"
    return re.search(pattern, text) is not None


def tags_for(row):
    text = " ".join([row["interest_area"], row["career_options"], row["pathway"]]).lower()
    return [tag for tag, words in INTEREST_TAGS.items() if any(keyword_hit(w, text) for w in words)]


def main():
    with open(CSV_FILE, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    db = sqlite3.connect(DB_FILE)
    db.executescript("""
        DROP TABLE IF EXISTS pathways;
        DROP TABLE IF EXISTS pathway_streams;
        DROP TABLE IF EXISTS pathway_interests;
        CREATE TABLE pathways (
            id INTEGER PRIMARY KEY, level TEXT, pathway TEXT, course_type TEXT,
            duration TEXT, eligibility TEXT, entrance_exam TEXT,
            interest_area TEXT, career_options TEXT, higher_studies TEXT);
        CREATE TABLE pathway_streams   (pathway_id INTEGER, stream TEXT);
        CREATE TABLE pathway_interests (pathway_id INTEGER, tag TEXT);
    """)

    for i, r in enumerate(rows, start=1):
        db.execute(
            "INSERT INTO pathways VALUES (?,?,?,?,?,?,?,?,?,?)",
            (i, r["current_level"], r["pathway"], r["course_type"], r["duration"],
             r["eligibility"], r["entrance_exam"], r["interest_area"],
             r["career_options"], r["higher_studies"]),
        )
        # Stream only restricts 12th-standard students; degree/PG rows are open.
        streams = parse_streams(r["stream"]) if r["current_level"] == "Intermediate / 12th" else ALL_STREAMS
        if not streams:  # a 12th row we could not parse: show it to everyone and warn
            print("WARNING unparsed stream:", r["stream"], "->", r["pathway"])
            streams = ALL_STREAMS
        db.executemany("INSERT INTO pathway_streams VALUES (?,?)", [(i, s) for s in streams])
        db.executemany("INSERT INTO pathway_interests VALUES (?,?)", [(i, t) for t in tags_for(r)])

    db.commit()
    n = db.execute("SELECT COUNT(*) FROM pathways").fetchone()[0]
    untagged = db.execute(
        "SELECT COUNT(*) FROM pathways WHERE id NOT IN (SELECT pathway_id FROM pathway_interests)").fetchone()[0]
    print(f"Loaded {n} pathways into {DB_FILE}. Rows with no interest tag: {untagged}")


if __name__ == "__main__":
    main()
