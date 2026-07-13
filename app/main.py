"""
Free Exercise + Rehab API (v2)
------------------------------
A free, self-hosted exercise database API with REAL animated GIFs,
covering both normal fitness exercises and a "rehab-friendly" filtered
subset for low-impact / joint-friendly programming.

Data source: exercise-library (MIT licensed)
https://github.com/mohamedatef90/exercise-library
1,112 exercises, each with a real animated GIF, sourced from ExerciseDB
(open source) with community-curated GIF demonstrations.

--------------------------------------------------------------------
HONEST NOTE ON "REHAB":
There is no dedicated free clinical rehab-exercise dataset. The
`is_rehab_friendly` flag here is a HEURISTIC, not a medical
classification: it marks exercises that use only low-impact / joint
friendly equipment (bodyweight, resistance bands, stability ball,
assisted machines, foam roller). It is NOT reviewed by a physical
therapist and should not replace professional guidance for anyone
recovering from an injury or managing a medical condition.
--------------------------------------------------------------------
"""

import json
import urllib.parse
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

DATA_PATH = Path(__file__).parent / "exercises.json"
GIF_BASE_URL = (
    "https://raw.githubusercontent.com/mohamedatef90/exercise-library/main/gifs/"
)

# Equipment considered low-impact / joint-friendly for the rehab heuristic.
REHAB_FRIENDLY_EQUIPMENT = {
    "body weight",
    "band",
    "resistance band",
    "assisted",
    "stability ball",
    "bosu ball",
    "roller",
    "wheel roller",
}

app = FastAPI(
    title="Free Exercise + Rehab API",
    description=(
        "Free, self-hosted exercise database (1,112 exercises) with real "
        "animated GIFs, muscle/equipment/body-part data, and a heuristic "
        "'rehab-friendly' filter for low-impact programming."
    ),
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

with open(DATA_PATH, "r", encoding="utf-8") as f:
    RAW_EXERCISES = json.load(f)


def is_rehab_friendly(exercise: dict) -> bool:
    equipment = exercise.get("equipment") or []
    if not equipment:
        return False
    return all(eq in REHAB_FRIENDLY_EQUIPMENT for eq in equipment)


def enrich(exercise: dict) -> dict:
    gif_file = exercise.get("gif")
    query = urllib.parse.quote(f"{exercise['name']} exercise how to")
    return {
        **exercise,
        "gif_url": (GIF_BASE_URL + gif_file) if gif_file else None,
        "video_search_url": f"https://www.youtube.com/results?search_query={query}",
        "is_rehab_friendly": is_rehab_friendly(exercise),
    }


EXERCISES = [enrich(e) for e in RAW_EXERCISES]
EXERCISES_BY_ID = {e["id"]: e for e in EXERCISES}


@app.get("/", tags=["meta"])
def root():
    return {
        "message": "Free Exercise + Rehab API is running.",
        "total_exercises": len(EXERCISES),
        "rehab_friendly_count": sum(1 for e in EXERCISES if e["is_rehab_friendly"]),
        "docs": "/docs",
        "disclaimer": (
            "is_rehab_friendly is a heuristic based on equipment type only. "
            "It is not medical advice or a PT-reviewed classification."
        ),
        "endpoints": [
            "/exercises",
            "/exercises/{id}",
            "/exercises/search?name=",
            "/exercises/bodyPart/{bodyPart}",
            "/exercises/muscle/{muscle}",
            "/exercises/equipment/{equipment}",
            "/exercises/rehab",
            "/meta/bodyParts",
            "/meta/muscles",
            "/meta/equipment",
        ],
    }


@app.get("/exercises", tags=["exercises"])
def list_exercises(
    limit: int = Query(20, ge=1, le=200),
    offset: int = Query(0, ge=0),
    bodyPart: Optional[str] = None,
    muscle: Optional[str] = None,
    equipment: Optional[str] = None,
    rehab_only: bool = False,
):
    results = EXERCISES
    if bodyPart:
        bp = bodyPart.lower()
        results = [e for e in results if bp in [x.lower() for x in e.get("bodyParts", [])]]
    if muscle:
        m = muscle.lower()
        results = [
            e
            for e in results
            if m in [x.lower() for x in e.get("targetMuscles", [])]
            or m in [x.lower() for x in e.get("secondaryMuscles", [])]
        ]
    if equipment:
        eq = equipment.lower()
        results = [e for e in results if eq in [x.lower() for x in e.get("equipment", [])]]
    if rehab_only:
        results = [e for e in results if e["is_rehab_friendly"]]

    total = len(results)
    page = results[offset : offset + limit]
    return {"count": total, "limit": limit, "offset": offset, "results": page}


@app.get("/exercises/rehab", tags=["rehab"])
def rehab_exercises(
    limit: int = Query(20, ge=1, le=200),
    offset: int = Query(0, ge=0),
    bodyPart: Optional[str] = None,
):
    results = [e for e in EXERCISES if e["is_rehab_friendly"]]
    if bodyPart:
        bp = bodyPart.lower()
        results = [e for e in results if bp in [x.lower() for x in e.get("bodyParts", [])]]
    total = len(results)
    page = results[offset : offset + limit]
    return {
        "count": total,
        "limit": limit,
        "offset": offset,
        "disclaimer": (
            "Heuristic filter based on equipment type only (bodyweight, bands, "
            "stability ball, assisted, roller). Not medically reviewed."
        ),
        "results": page,
    }


@app.get("/exercises/search", tags=["exercises"])
def search_exercises(name: str = Query(..., min_length=1)):
    q = name.lower()
    matches = [e for e in EXERCISES if q in e["name"].lower()]
    return {"count": len(matches), "results": matches}


@app.get("/exercises/bodyPart/{bodyPart}", tags=["exercises"])
def by_bodypart(bodyPart: str):
    bp = bodyPart.lower()
    matches = [e for e in EXERCISES if bp in [x.lower() for x in e.get("bodyParts", [])]]
    if not matches:
        raise HTTPException(404, f"No exercises found for bodyPart '{bodyPart}'")
    return {"count": len(matches), "results": matches}


@app.get("/exercises/muscle/{muscle}", tags=["exercises"])
def by_muscle(muscle: str):
    m = muscle.lower()
    matches = [
        e
        for e in EXERCISES
        if m in [x.lower() for x in e.get("targetMuscles", [])]
        or m in [x.lower() for x in e.get("secondaryMuscles", [])]
    ]
    if not matches:
        raise HTTPException(404, f"No exercises found for muscle '{muscle}'")
    return {"count": len(matches), "results": matches}


@app.get("/exercises/equipment/{equipment}", tags=["exercises"])
def by_equipment(equipment: str):
    eq = equipment.lower()
    matches = [e for e in EXERCISES if eq in [x.lower() for x in e.get("equipment", [])]]
    if not matches:
        raise HTTPException(404, f"No exercises found for equipment '{equipment}'")
    return {"count": len(matches), "results": matches}


@app.get("/exercises/{exercise_id}", tags=["exercises"])
def get_exercise(exercise_id: str):
    exercise = EXERCISES_BY_ID.get(exercise_id)
    if not exercise:
        raise HTTPException(404, f"Exercise '{exercise_id}' not found")
    return exercise


@app.get("/meta/bodyParts", tags=["meta"])
def list_bodyparts():
    bps = set()
    for e in EXERCISES:
        bps.update(e.get("bodyParts", []))
    return sorted(bps)


@app.get("/meta/muscles", tags=["meta"])
def list_muscles():
    muscles = set()
    for e in EXERCISES:
        muscles.update(e.get("targetMuscles", []))
        muscles.update(e.get("secondaryMuscles", []))
    return sorted(muscles)


@app.get("/meta/equipment", tags=["meta"])
def list_equipment():
    equipment = set()
    for e in EXERCISES:
        equipment.update(e.get("equipment", []))
    return sorted(equipment)
