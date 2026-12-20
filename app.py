"""Step 3: a small web API around recommend(). Run with:

    pip install fastapi uvicorn
    uvicorn app:app --reload

Then open http://127.0.0.1:8000        (the website)
and       http://127.0.0.1:8000/docs   (interactive API page, great for demos)
"""
from typing import List, Optional

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from recommender import get_interest_tags, recommend

app = FastAPI(title="EduPath API")


class Profile(BaseModel):
    level: str
    stream: Optional[str] = None
    percentage: Optional[float] = None
    interests: List[str] = []


@app.get("/api/interests")
def interests():
    return get_interest_tags()


@app.post("/api/recommend")
def recommend_endpoint(profile: Profile):
    results = recommend(profile.level, profile.stream, profile.percentage, profile.interests)
    return {"count": len(results), "results": results}


# Serve the website last, so it does not hide the /api routes.
app.mount("/", StaticFiles(directory="static", html=True), name="static")
