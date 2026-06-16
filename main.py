from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import random
from typing import Optional
from functools import lru_cache

app = FastAPI(
    title="CEFR Texts API",
    description="1494 CEFR-leveled English reading texts",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)

VALID_LEVELS = {"A1", "A2", "B1", "B2", "C1", "C2"}

# ── Load data once at startup ────────────────────────────────────────────────
@lru_cache(maxsize=1)
def load_data() -> dict[str, list[dict]]:
    df = pd.read_excel("cefr_leveled_texts_edited.xlsx", header=1)
    df.columns = ["text", "label"]
    df = df.dropna(subset=["text", "label"])
    df["id"] = range(1, len(df) + 1)
    grouped: dict[str, list[dict]] = {}
    for level in VALID_LEVELS:
        subset = df[df["label"] == level][["id", "text", "label"]]
        grouped[level] = subset.to_dict(orient="records")
    return grouped

@app.on_event("startup")
async def startup():
    load_data()  # warm cache


# ── Endpoints ────────────────────────────────────────────────────────────────

@app.get("/")
def root():
    data = load_data()
    return {
        "name": "CEFR Texts API",
        "total_texts": sum(len(v) for v in data.values()),
        "levels": {k: len(v) for k, v in data.items()},
        "endpoints": [
            "GET /texts?level=B1&page=1&limit=20",
            "GET /texts/{id}",
            "GET /random?level=A2",
            "GET /levels",
        ]
    }


@app.get("/levels")
def get_levels():
    data = load_data()
    return {level: len(texts) for level, texts in sorted(data.items())}


@app.get("/texts")
def get_texts(
    level: Optional[str] = Query(None, description="CEFR level: A1 A2 B1 B2 C1 C2"),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
):
    data = load_data()

    if level:
        level = level.upper()
        if level not in VALID_LEVELS:
            raise HTTPException(400, f"Invalid level. Choose from: {sorted(VALID_LEVELS)}")
        texts = data[level]
    else:
        texts = [item for items in data.values() for item in items]

    total = len(texts)
    start = (page - 1) * limit
    end = start + limit
    page_texts = texts[start:end]

    return {
        "total": total,
        "page": page,
        "limit": limit,
        "pages": (total + limit - 1) // limit,
        "results": page_texts,
    }


@app.get("/texts/{text_id}")
def get_text(text_id: int):
    data = load_data()
    for texts in data.values():
        for t in texts:
            if t["id"] == text_id:
                return t
    raise HTTPException(404, f"Text with id={text_id} not found")


@app.get("/random")
def get_random(
    level: Optional[str] = Query(None, description="CEFR level: A1 A2 B1 B2 C1 C2"),
    count: int = Query(1, ge=1, le=20),
):
    data = load_data()

    if level:
        level = level.upper()
        if level not in VALID_LEVELS:
            raise HTTPException(400, f"Invalid level. Choose from: {sorted(VALID_LEVELS)}")
        pool = data[level]
    else:
        pool = [item for items in data.values() for item in items]

    count = min(count, len(pool))
    return {"results": random.sample(pool, count)}
