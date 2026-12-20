"""Step 2: the recommendation logic. Pure Python + SQL, no web code.

Try it in Jupyter:
    from recommender import recommend
    recommend("Intermediate / 12th", "MPC", 85, ["Technology & coding", "Data & maths"])
"""
import sqlite3

DB_FILE = "edupath.db"

# PLACEHOLDER percentage hints. The dataset has no cutoff column, so these are
# rough assumptions used only for a soft note (never to hide a course).
# Replace them with real figures from the colleges / exams you care about.
PERCENT_HINTS = [
    ("Engineering", 60),
    ("Healthcare", 50),
    ("Allied Health", 50),
    ("Defence", 50),
    ("Professional Qualification", 50),
]


def percentage_note(course_type, percentage):
    if percentage is None:
        return ""
    for keyword, minimum in PERCENT_HINTS:
        if keyword.lower() in course_type.lower():
            if percentage >= minimum:
                return f"Your {percentage:g}% is above the rough {minimum}% guide. Check the exact cutoff."
            return f"Your {percentage:g}% is below the rough {minimum}% guide. Check the exact cutoff before applying."
    return "Eligibility depends on the college or entrance exam rank."


def get_interest_tags():
    db = sqlite3.connect(DB_FILE)
    tags = [r[0] for r in db.execute("SELECT DISTINCT tag FROM pathway_interests ORDER BY tag")]
    db.close()
    return tags


def recommend(level, stream=None, percentage=None, interests=None):
    """Return matching pathways, best match first (most interests matched)."""
    interests = interests or []
    db = sqlite3.connect(DB_FILE)
    db.row_factory = sqlite3.Row

    sql = """
        SELECT p.*, COUNT(DISTINCT i.tag) AS hits
        FROM pathways p
        LEFT JOIN pathway_interests i
               ON i.pathway_id = p.id AND i.tag IN ({marks})
        WHERE p.level = ?
    """.format(marks=",".join("?" * len(interests)) or "NULL")
    params = list(interests) + [level]

    if stream:  # the stream must be one of the pathway's allowed streams
        sql += " AND p.id IN (SELECT pathway_id FROM pathway_streams WHERE stream = ?)"
        params.append(stream)

    sql += " GROUP BY p.id"
    if interests:
        sql += " HAVING hits > 0"
    sql += " ORDER BY hits DESC, p.pathway"

    results = []
    for row in db.execute(sql, params):
        item = dict(row)
        item["matched"] = item.pop("hits")
        item["percentage_note"] = percentage_note(item["course_type"], percentage)
        results.append(item)
    db.close()
    return results


if __name__ == "__main__":
    for r in recommend("Intermediate / 12th", "MPC", 85, ["Technology & coding", "Data & maths"])[:5]:
        print(r["matched"], r["pathway"], "|", r["percentage_note"])
