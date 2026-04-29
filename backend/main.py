"""
FastAPI application — MumzMatch Gift Finder API

Endpoints:
  POST /api/find-gifts   — main gift-finder endpoint
  GET  /api/health       — health check (also validates env)
  GET  /api/catalog      — return the full product catalog (for frontend display)
"""

from __future__ import annotations

import os
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import ValidationError
from dotenv import load_dotenv

load_dotenv(override=True)

from agent import run_gift_finder
from models import GiftFinderRequest, GiftFinderResponse
from products import CATALOG


# ── App Setup ─────────────────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Validate configuration on startup."""
    key = os.environ.get("GEMINI_API_KEY", "")
    if not key:
        print(
            "\n⚠️  WARNING: GEMINI_API_KEY is not set. "
            "The /api/find-gifts endpoint will fail until you set it.\n"
            "Get a free key at https://aistudio.google.com/app/apikey\n"
        )
    yield


app = FastAPI(
    title="MumzMatch Gift Finder API",
    description="AI-powered bilingual gift recommendation engine for Mumzworld",
    version="1.0.0",
    lifespan=lifespan,
)

# Allow the local frontend to call the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Endpoints ─────────────────────────────────────────────────────────────────


@app.get("/api/health")
def health():
    """Quick health check — returns whether the API key is configured."""
    has_key = bool(os.environ.get("GEMINI_API_KEY"))
    return {
        "status": "ok",
        "api_key_configured": has_key,
        "model": "gemini-1.5-flash",
    }


@app.get("/api/catalog")
def get_catalog():
    """Return the full product catalog for frontend reference."""
    return {"products": CATALOG, "total": len(CATALOG)}


@app.post("/api/find-gifts", response_model=GiftFinderResponse)
def find_gifts(request: GiftFinderRequest):
    """
    Main gift-finder endpoint.

    Accepts a natural-language gift query in English or Arabic and returns
    a validated, bilingual gift recommendation list.

    Failure modes (returned as structured errors, not silent):
    - 400: Query too short or malformed
    - 422: Model output failed schema validation
    - 500: Model call failed (network, quota, etc.)
    """
    start = time.perf_counter()

    try:
        result = run_gift_finder(request)
    except ValueError as exc:
        # Schema validation failure or JSON parse error — these are 422
        raise HTTPException(status_code=422, detail=str(exc))
    except EnvironmentError as exc:
        # Missing API key
        raise HTTPException(status_code=500, detail=str(exc))
    except Exception as exc:
        # Unexpected errors (network, quota exhausted, invalid API key, etc.)
        # Returning 400 instead of 500 ensures CORS headers apply nicely so the UI can read the message!
        raise HTTPException(
            status_code=400,
            detail=f"Model call failed: {type(exc).__name__}: {exc}",
        )

    elapsed = time.perf_counter() - start
    # Return response with timing header for transparency
    response = JSONResponse(
        content=result.model_dump(),
        headers={"X-Response-Time-Ms": str(int(elapsed * 1000))},
    )
    return response
