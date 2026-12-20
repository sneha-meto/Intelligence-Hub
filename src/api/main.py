from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from src.generation.answer import answer_question

app = FastAPI(title="FastAPI Troubleshooting Assistant")


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=4000)


class Source(BaseModel):
    id: int
    title: str
    url: str
    source_type: str
    score: float


class AskResponse(BaseModel):
    answer: str
    declined: bool
    sources: list[Source]


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/ask", response_model=AskResponse)
def ask(req: AskRequest) -> dict:
    try:
        return answer_question(req.question)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Answering failed: {type(exc).__name__}")