"""
MumzMatch Gift-Finder Agent

Architecture:
  1. A SYSTEM PROMPT that gives the LLM its role, constraints, and the full
     product catalog as grounding context.
  2. A single LLM call that must return a JSON object conforming to
     GiftFinderResponse.  We use Gemini's JSON mode (response_mime_type) to
     force valid JSON, then parse + validate with Pydantic.
  3. If Pydantic validation fails (e.g. budget exceeded, empty why_ar) we
     surface the structured error rather than silently returning partial data.

Why one call instead of an agent loop?
  The catalog is small enough to fit in context.  A single call is cheaper,
  faster, and more deterministic.  We add a tool-use "agent loop" pattern for
  the follow-up clarification feature (ask_clarification tool).

Why Gemini?
  Free tier is generous (15 req/min, 1M tokens/day), JSON mode is native,
  and Arabic quality is strong compared to many alternatives.
"""

from __future__ import annotations

import json
import os
import re
from typing import Any

import google.generativeai as genai
from pydantic import ValidationError
from dotenv import load_dotenv

load_dotenv(override=True)

from models import GiftFinderRequest, GiftFinderResponse
from products import get_catalog_text

# ── Configuration ─────────────────────────────────────────────────────────────

GEMINI_MODEL = "gemini-2.5-flash-lite"

# ── System Prompt ─────────────────────────────────────────────────────────────

SYSTEM_PROMPT = """You are MumzMatch, the smart gift-finder for Mumzworld — the
leading baby & mom e-commerce platform in the Gulf.

YOUR JOB
--------
Given a natural-language gift query in English or Arabic, return a JSON object
that recommends 1–5 products from the catalog below.

RULES YOU MUST FOLLOW
---------------------
1. Only recommend products that appear in the CATALOG below. Do NOT invent
   product IDs or details.
2. If the query has a budget (e.g. "under 200 AED"), never recommend a product
   priced more than 15% above that budget.
3. If the query is completely out of scope (e.g. "buy me a car"), set
   refused=true, leave recommendations empty, and explain why in both languages.
4. If you are uncertain (e.g. gender not specified, age range is ambiguous),
   add an honest caveat in both languages — do NOT invent certainty.
5. Arabic output must read as natural Arabic copy written by a native speaker,
   not a word-for-word translation. Use خليجي/فصحى blend appropriate for a UAE
   shopping context.
6. The why_en and why_ar fields must reference something specific from the
   query — not generic marketing copy.

OUTPUT FORMAT
-------------
Return ONLY valid JSON matching this schema exactly:

{
  "query_understood_en": "<restatement in English>",
  "query_understood_ar": "<restatement in Arabic>",
  "budget_aed": <number or null>,
  "recipient_age_months": <number or null>,
  "recommendations": [
    {
      "product_id": "<CATALOG ID>",
      "name_en": "<exact English name from catalog>",
      "name_ar": "<exact Arabic name from catalog>",
      "price_aed": <number>,
      "category": "<category>",
      "age_range": "<age range>",
      "why_en": "<specific reason in English, min 20 chars>",
      "why_ar": "<specific reason in Arabic, min 20 chars>",
      "confidence": <0.0–1.0>
    }
  ],
  "caveat_en": "<optional uncertainty note in English or null>",
  "caveat_ar": "<optional uncertainty note in Arabic or null>",
  "refused": false,
  "refusal_reason_en": null,
  "refusal_reason_ar": null
}

PRODUCT CATALOG
---------------
""" + get_catalog_text()


# ── Agent ─────────────────────────────────────────────────────────────────────


def build_client() -> genai.GenerativeModel:
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise EnvironmentError(
            "GEMINI_API_KEY environment variable is not set. "
            "Get a free key at https://aistudio.google.com/app/apikey"
        )
    genai.configure(api_key=api_key)
    return genai.GenerativeModel(
        model_name=GEMINI_MODEL,
        system_instruction=SYSTEM_PROMPT,
        generation_config=genai.types.GenerationConfig(
            response_mime_type="application/json",
            temperature=0.3,   # low for consistent structured output
            max_output_tokens=4096,
        ),
        safety_settings=[
            {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_NONE"},
            {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_NONE"},
            {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_NONE"},
            {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_NONE"},
        ],
    )


_model: genai.GenerativeModel | None = None


def get_model() -> genai.GenerativeModel:
    global _model
    if _model is None:
        _model = build_client()
    return _model


def _extract_json(text: str) -> Any:
    """Extract JSON from model output, stripping markdown fences if present."""
    text = text.strip()
    # Remove ```json ... ``` fences if the model adds them despite JSON mode
    fenced = re.search(r"```(?:json)?\s*([\s\S]+?)```", text)
    if fenced:
        text = fenced.group(1).strip()
    return json.loads(text)


def run_gift_finder(request: GiftFinderRequest) -> GiftFinderResponse:
    """
    Main agent entry point.

    Returns a validated GiftFinderResponse on success.
    Raises ValueError with a human-readable message on validation failure
    (so the API layer can return a 422 with detail).
    """
    model = get_model()

    user_message = f"Query: {request.query}\nPreferred language: {request.language}"

    response = model.generate_content(user_message)
    raw_text = response.text

    # Parse JSON
    try:
        raw_data = _extract_json(raw_text)
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"Model returned invalid JSON: {exc}\n\nRaw output:\n{raw_text[:500]}"
        ) from exc

    # Validate via Pydantic
    try:
        result = GiftFinderResponse.model_validate(raw_data)
    except ValidationError as exc:
        # Surface the full validation error — important for eval transparency
        raise ValueError(
            f"Structured output failed schema validation:\n{exc}\n\n"
            f"Raw data:\n{json.dumps(raw_data, ensure_ascii=False, indent=2)[:800]}"
        ) from exc

    return result
