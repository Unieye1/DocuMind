import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from pydantic import BaseModel, Field
from sentence_transformers import CrossEncoder
from starlette.concurrency import run_in_threadpool


# Request schema
class RerankRequest(BaseModel):
    query: str = Field(min_length=1)
    chunks: list[str] = Field(min_length=1)
    top_k: int = Field(default=5, ge=1)


# Response schemas
class RerankResult(BaseModel):
    chunk: str
    score: float


class RerankResponse(BaseModel):
    results: list[RerankResult]


# Application lifespan
@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Loading reranker model...")

    model = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2", device="cuda")

    app.state.reranker = model
    app.state.inference_lock = asyncio.Lock()

    actual_device = next(model.model.parameters()).device

    print(f"Reranker loaded successfully on: {actual_device}")

    yield

    print("Shutting down reranker service...")


app = FastAPI(lifespan=lifespan)


# Health check
@app.get("/health")
async def health():
    return {"status": "healthy"}


# Reranking endpoint
@app.post("/rerank", response_model=RerankResponse)
async def rerank(payload: RerankRequest):

    model = app.state.reranker

    pairs = [[payload.query, chunk] for chunk in payload.chunks]

    # Run inference outside the event loop.
    # Serialize inference to avoid competing GPU requests.
    async with app.state.inference_lock:
        scores = await run_in_threadpool(model.predict, pairs)

    results = [
        RerankResult(chunk=chunk, score=float(score))
        for chunk, score in zip(payload.chunks, scores)
    ]

    results.sort(key=lambda item: item.score, reverse=True)

    return RerankResponse(results=results[: payload.top_k])
