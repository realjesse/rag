import os
from functools import cache
from pathlib import Path
from threading import Lock
from typing import Annotated, Any

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

from backend.generation import GenerationError, generate_answer
from backend.retrieval.retrieval import PassageIndex

app = FastAPI()
DEFAULT_INDEX_PATH = Path(__file__).parent / "indexing" / "data" / "index_records.jsonl"
index_lock = Lock()


class GenerateRequest(BaseModel):
    question: str = Field(min_length=1)
    top_k: int = Field(default=5, ge=1, le=100)


@cache
def load_index() -> PassageIndex:
    return PassageIndex(Path(os.getenv("RAG_INDEX_PATH", str(DEFAULT_INDEX_PATH))))


@app.get("/")
async def root():
    return {"message": "Hello World"}


def retrieve_passages(query: str, top_k: int) -> list[dict[str, Any]]:
    try:
        with index_lock:
            index = load_index()
    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=503, detail="Retrieval index is unavailable."
        ) from exc
    return index.search(query, top_k)


@app.get("/retrieve")
def retrieve(
    q: Annotated[str, Query(min_length=1)],
    top_k: Annotated[int, Query(ge=1, le=100)] = 5,
):
    query = q.strip()
    if not query:
        raise HTTPException(status_code=422, detail="Query must contain text.")
    return {"results": retrieve_passages(query, top_k)}


@app.post("/generate")
def generate(request: GenerateRequest):
    question = request.question.strip()
    if not question:
        raise HTTPException(status_code=422, detail="Question must contain text.")

    sources = retrieve_passages(question, request.top_k)
    try:
        answer = generate_answer(question, sources)
    except GenerationError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    if not answer:
        raise HTTPException(
            status_code=502, detail="llama.cpp returned no answer text."
        )
    return {"answer": answer, "sources": sources}
