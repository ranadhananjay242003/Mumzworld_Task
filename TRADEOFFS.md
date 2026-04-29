# MumzMatch — Architecture & Tradeoffs

This document outlines the design decisions, technology choices, and tradeoffs made during the development of MumzMatch.

## 1. Architecture: Single-Call vs. Agentic Loops

**Decision:** We used a single, heavily-grounded LLM call instead of a multi-step "ReAct" agent loop.

- **Pros:** 
    - **Latency:** Results return in ~1.5s vs 5s+ for multi-turn agents.
    - **Determinism:** Less risk of "infinite search loops" where an agent gets lost in the catalog.
    - **Cost:** Uses significantly fewer tokens by avoiding repetitive round-trips.
- **Why it works:** The synthetic catalog (40 items) fits easily within the context window. We provide the full catalog as a "Source of Truth" in the system prompt.

## 2. Model Selection: Gemini 2.5 Flash Lite

**Decision:** Switched from 2.0-Flash to 2.5-Flash-Lite.

- **Reasoning:** While Gemini 2.0 is powerful, its free-tier limits (20 requests/day) are too restrictive for a production demo. **2.5-Flash-Lite** provides:
    - Higher rate limits (thousands of free daily requests).
    - Excellent Arabic tokenization.
    - Native JSON mode which is 100% reliable for schema validation.

## 3. Validation: Pydantic Hard-Gate

**Decision:** No data reaches the frontend without passing a Pydantic v2 `model_validate()` check.

- **Tradeoff:** If the model makes a tiny mistake (e.g. recommending 0 items when it should have refused), the API returns a 422 error instead of showing "bad" data.
- **Benefit:** We prioritize **Data Integrity** over "always showing something". This prevents business logic violations (like exceeding budget) from ever being visible to the Mom.

## 4. Tech Stack: Vanilla vs. Frameworks

**Decision:** Used FastAPI (Backend) and Vanilla HTML/CSS/JS (Frontend).

- **Tradeoff:** No React/Vue state management.
- **Rationale:** 
    - **Portability:** The frontend runs instantly from a `file://` or `http.server` with zero build/npm overhead.
    - **Performance:** Zero Javascript bundle overhead leads to "instant" UI feel.
    - **Focus:** Allowed us to spend more time on AI logic and Evaluation rather than fighting frontend build tools.

## 5. Scoping & Cuts

To meet the deadline, we made the following strategic cuts:
1. **Vector Database:** At 40 products, a vector DB (Chroma/Pinecone) adds point-of-failure without performance gain. We kept the catalog in-memory.
2. **Persistent Memory:** Each session is a fresh start. We prioritized the *Gift Finding* accuracy over *Conversation History*.
3. **Live API Integration:** Used a static `products.py` catalog to ensure 100% uptime and deterministic evaluation results.

---

## 6. Future Roadmap

1. **Semantic Search:** Implement RAG (Retrieval-Augmented Generation) once the catalog scales beyond ~500 items.
2. **Multi-turn Clarification:** Use a tool-calling loop (e.g. `ask_clarification`) to have the AI proactively ask "Boy or girl?" or "Which specific milestone?".
3. **Fine-Tuning:** Fine-tune Gemini on actual Mumzworld product descriptions to match the brand's exact tone of voice in Arabic.
