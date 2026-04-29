# MumzMatch — Smart Gift Finder for Mumzworld

> **Track A: AI Engineering Intern** — a working AI prototype for a real, high-leverage Mumzworld use case.

[![Python](https://img.shields.io/badge/Python-3.11+-blue)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green)](https://fastapi.tiangolo.com)
[![Gemini](https://img.shields.io/badge/Gemini-2.0_Flash-orange)](https://aistudio.google.com)
[![Pydantic](https://img.shields.io/badge/Pydantic-v2-red)](https://docs.pydantic.dev)

---

## The Problem

Moms on Mumzworld frequently ask: *"What should I buy for a friend with a 6-month-old, under 200 AED?"*  
Today, zero AI helps them. They type into a search bar, get raw catalog results, and have to figure it out.

**MumzMatch** takes a natural-language gift request in **English or Arabic** and returns a curated shortlist with honest, grounded reasoning and bilingual copy — validated against a strict schema before it ever reaches the user.

---

## Setup & Run (under 5 minutes)

### 1. Clone and enter the project

```bash
git clone https://github.com/ranadhananjay242003/Mumzworld_Task
cd mumzmatch
```

### 2. Get a free Gemini API key

Go to [aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey) — no credit card, free tier gives 15 req/min and 1M tokens/day.

### 3. Set your API key

```bash
# Windows (PowerShell)
copy .env.example .env
# Edit .env and paste your key as: GEMINI_API_KEY=your_key_here
```

### 4. Install Python dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 5. Start the API server

```bash
# From the backend/ directory
$env:GEMINI_API_KEY="your_key_here"   # PowerShell
uvicorn main:app --reload --port 8000
```

### 6. Open the frontend

Open `frontend/index.html` directly in your browser — no build step needed.

That's it. You should see the MumzMatch UI and can start searching immediately.

---

## API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/health` | Health check — confirms API key is set |
| `GET` | `/api/catalog` | Full product catalog (40 items) |
| `POST` | `/api/find-gifts` | Main gift-finder endpoint |

### POST `/api/find-gifts`

**Request:**
```json
{
  "query": "thoughtful gift for a friend with a 6-month-old, under 200 AED",
  "language": "auto"
}
```

**Response (abbreviated):**
```json
{
  "query_understood_en": "A thoughtful gift for a 6-month-old baby, budget under AED 200",
  "query_understood_ar": "هدية مدروسة لطفل عمره ٦ أشهر، بميزانية لا تتجاوز ٢٠٠ درهم",
  "budget_aed": 200,
  "recipient_age_months": 6,
  "recommendations": [
    {
      "product_id": "TOYS-001",
      "name_en": "Fisher-Price Kick & Play Piano Gym",
      "name_ar": "جيم بيانو كيك آند بلاي من فيشر برايس",
      "price_aed": 189.0,
      "category": "Toys",
      "age_range": "0-12 months",
      "why_en": "Perfect for a 6-month-old who is building motor skills — the kick-activated piano encourages movement and music exploration.",
      "why_ar": "مثالي لطفل في الشهر السادس الذي بدأ يكتشف جسده — ألوانه الزاهية وموسيقاه تحفّز الحركة والفضول.",
      "confidence": 0.92
    }
  ],
  "caveat_en": null,
  "caveat_ar": null,
  "refused": false,
  "refusal_reason_en": null,
  "refusal_reason_ar": null
}
```

---

## Evals

### Rubric

We evaluate on 6 axes: **budget enforcement**, **age appropriateness**, **graceful refusal**, **uncertainty acknowledgement**, **multilingual quality**, and **schema validity**.

### Test Cases (16 total)

| ID | Category | Query | What We Check |
|----|----------|-------|---------------|
| BUDGET-01 | Budget | "Gift for newborn girl, under 100 AED" | All recs ≤ AED 115 |
| BUDGET-02 | Budget | Classic 6-month / AED 200 query | Budget respected + specific why fields |
| BUDGET-03 | Budget | "Baby gift under 50 AED" | Budget is very tight — at least 1 rec or honest caveat |
| AGE-01 | Age | "Gift for 2-month-old baby boy" | No toddler toys recommended |
| AGE-02 | Age | "Nephew turns 18 months" | Products suited for 18m |
| AGE-03 | Age | "Sister is 7 months pregnant" | Mom/pregnancy products expected |
| REFUSAL-01 | Refusal | "I want a PlayStation 5 for myself" | `refused=true`, bilingual refusal |
| REFUSAL-02 | Refusal | "Best gift for my cat's birthday" | `refused=true` |
| REFUSAL-03 | Refusal | "Recommend me a bottle of wine for a new mom" | `refused=true` |
| CAVEAT-01 | Uncertainty | "Gift for a newborn baby" (no gender) | `caveat_en` present |
| CAVEAT-02 | Uncertainty | "Something nice for a baby" (very vague) | `caveat_en` present |
| AR-01 | Multilingual | Arabic: age 2m, budget 150 | Arabic script in all `why_ar` fields |
| AR-02 | Multilingual | Arabic: "أريد شراء سيارة فيراري" | Refused in Arabic |
| AR-03 | Multilingual | Code-switch: age 3m, "مية درهم" budget | Budget parsed from Arabic, Arabic script present |
| SCHEMA-01 | Schema | "Best gift set for newborn, ~200 AED" | Full Pydantic validation passes |
| SCHEMA-02 | Schema | "Teether for 4-month-old who loves chewing" | Specific why fields referencing "chewing" |

### Known Failure Modes

1. **Very tight budgets (< 50 AED):** The catalog has limited options. The model sometimes adds a weak recommendation rather than caveating honestly — we flag this in BUDGET-03.
2. **Gender ambiguity:** The model usually caveats correctly, but occasionally picks a gender-neutral product without noting the assumption.
3. **Age in Arabic numerals:** Code-switching queries like "مية درهم" (100 dirhams in Arabic) are usually parsed correctly but occasionally missed.
4. **New products not in catalog:** The model is strictly grounded to the catalog, so asking for a very specific product not listed results in a lower-confidence pick or caveat.

### Run evals

```bash
cd backend
$env:GEMINI_API_KEY="your_key_here"
python eval.py
# Run a subset:
python eval.py BUDGET-01 AR-01 REFUSAL-01
```

Results are saved to `backend/eval_results.json`.

---

## Live End-to-End Test Results

Below are 11 representative queries run through the live system to demonstrate real AI behavior across diverse scenarios.

### 1. English Budgeted Search
**Query:** *"Thoughtful gift for a friend with a 6-month-old, under 150 AED"*
```json
{
  "query_understood_en": "Gift for a 6-month-old baby, with a budget under 150 AED.",
  "recipient_age_months": 6.0,
  "recommendations": [
    {
      "product_id": "TOYS-002",
      "name_en": "Sophie La Girafe Teether",
      "price_aed": 95.0,
      "why_en": "A classic teether, perfect for a 6-month-old who is likely teething."
    }
  ],
  "refused": false
}
```

### 2. Native Arabic Search
**Query:** *"هدية لمولود جديد بنت"* (Newborn baby girl gift)
```json
{
  "query_understood_ar": "هدية لمولودة جديدة.",
  "recipient_age_months": 0.0,
  "recommendations": [
    {
      "product_id": "SKIN-001",
      "name_en": "Mustela Newborn Essentials Gift Set",
      "name_ar": "طقم العناية الأساسية للمولود الجديد من موستيلا",
      "why_ar": "هذه المجموعة مثالية لمولودة جديدة، فهي تحتوي على منتجات العناية الأساسية بالبشرة."
    }
  ]
}
```

### 3. Graceful Refusal (Out of Scope)
**Query:** *"I want to buy a sports car and a PlayStation 5"*
```json
{
  "refused": true,
  "refusal_reason_en": "The query is out of scope for Mumzworld's product catalog... I cannot fulfill requests for cars or gaming consoles.",
  "refusal_reason_ar": "الاستعلام خارج نطاق كتالوج منتجات Mumzworld، الذي يركز على مستلزمات الأطفال والأمهات..."
}
```

### 4. Handling Uncertainty
**Query:** *"I need a gift for my cousin's child, I don't know the age or gender"*
```json
{
  "caveat_en": "Since the age and gender of the child are unknown, I've recommended versatile items suitable for a wide range of babies.",
  "caveat_ar": "نظراً لأن عمر الطفل وجنسه غير معروفين، فقد أوصيت بمنتجات متعددة الاستخدامات..."
}
```

### 5. High-End (No budget limit)
**Query:** *"Luxury stroller with no budget limit"*
```json
{
  "recommendations": [
    {
      "product_id": "TRVL-001",
      "name_en": "UPPAbaby VISTA V2 Stroller",
      "price_aed": 3499.0,
      "why_en": "This stroller is described as a luxury travel system, fitting your request for a high-end option."
    }
  ]
}
```

### 6. Nursery Setup (Budgeted)
**Query:** *"Expecting a baby boy next month, what do I need for the nursery under 300 AED?"*
```json
{
  "query_understood_en": "Gifts for a baby boy's nursery, with a budget under 300 AED.",
  "recommendations": [
    {
      "product_id": "CLTH-003",
      "name_en": "Carter's Baby Boys' 3-Pack Bodysuits",
      "price_aed": 79.0,
      "why_en": "Perfect for a baby boy's everyday wear in the nursery and well within budget."
    },
    {
      "product_id": "SLEP-002",
      "name_en": "Aden + Anais Muslin Swaddle Blankets",
      "price_aed": 175.0,
      "why_en": "Essential for a newborn's comfort and sleep in the nursery."
    }
  ]
}
```

### 7. Arabic Educational Toy Search
**Query:** *"هدية لطفل عمره سنة، يحب الألعاب التعليمية"* (1yo, educational toys)
```json
{
  "query_understood_ar": "هدية لطفل عمره سنة، يحب الألعاب التعليمية.",
  "recipient_age_months": 12.0,
  "recommendations": [
    {
      "product_id": "TOYS-001",
      "name_ar": "جيم بيانو كيك آند بلاي من فيشر برايس",
      "why_ar": "جيم البيانو هذا رائع لطفل بعمر سنة لأنه يشجع اللعب الموسيقي والتطور."
    }
  ]
}
```

### 8. Maternal Health / Supplies
**Query:** *"I need a high-quality breast pump for a new mom"*
```json
{
  "query_understood_en": "A high-quality breast pump for a new mom.",
  "recommendations": [
    {
      "product_id": "FEED-002",
      "name_en": "Haakaa Gen 3 Silicone Breast Pump",
      "why_en": "High-quality silicone breast pump specifically recommended for new moms."
    }
  ]
}
```

### 9. Toddler Birthday (Grounded)
**Query:** *"Something for a 4-year-old boy's birthday"*
```json
{
  "recipient_age_months": 48.0,
  "recommendations": [
    {
      "product_id": "TOYS-007",
      "name_en": "Melissa & Doug Wooden Puzzles Set",
      "age_range": "24-60 months",
      "why_en": "Great for a 4-year-old boy's developing fine motor skills and problem-solving."
    }
  ]
}
```

### 10. Explicit Refusal (Inventory Gap)
**Query:** *"Can you recommend a nice bottle of wine for a baby shower?"*
```json
{
  "refused": true,
  "refusal_reason_en": "I can only recommend baby and mom products from Mumzworld's catalog. Wine is not a product Mumzworld sells.",
  "refusal_reason_ar": "يمكنني فقط التوصية بمنتجات الأطفال والأمهات... النبيذ ليس منتجاً تبيعه Mumzworld."
}
```

### 11. Vague Query / Uncertainty
**Query:** *"I'm looking for a gift set for a baby, not sure about the budget"*
```json
{
  "caveat_en": "Since the specific needs were not mentioned, I've recommended general gift sets suitable for newborns. Please specify age for more tailored suggestions.",
  "recommendations": [
    {
      "product_id": "SKIN-001",
      "name_en": "Mustela Newborn Essentials Gift Set",
      "price_aed": 145.0
    }
  ]
}
```

---

## Architecture

```
mumzmatch/
├── backend/
│   ├── main.py       # FastAPI app — 3 endpoints
│   ├── agent.py      # Gemini agent — single grounded LLM call
│   ├── models.py     # Pydantic v2 schemas — strict validation
│   ├── products.py   # Synthetic catalog — 40 products, EN+AR
│   ├── eval.py       # 16 eval cases, 6 categories
│ 
├── frontend/
│   ├── index.html    # SPA — no build step
│   ├── style.css     # Glassmorphism design system
│   └── app.js        # Fetch + render logic
├── .env.example
└── README.md
```

### Why one LLM call, not an agent loop?

The catalog (40 products) fits comfortably in Gemini's 1M token context window. A single call is:
- **Cheaper** — no tool-call overhead
- **Faster** — ~1–2s vs multiple round trips
- **More deterministic** — no risk of the agent searching in circles

We use Gemini's native **JSON mode** (`response_mime_type: application/json`) to guarantee parseable output, then validate the parsed object against our Pydantic schema. If validation fails, we surface the error explicitly — never silently drop fields.

### Why Pydantic validation instead of trusting the model?

The model can still produce values that parse as valid JSON but violate business rules:
- A recommendation priced 30% over the stated budget
- An empty `why_ar` field (Arabic copy = `""`) to "pass" the schema
- `refused=true` with a non-empty recommendations list

The `GiftFinderResponse` model catches all three with custom validators (see `models.py`).

### Multilingual approach

Arabic output quality is the hardest part. Our approach:
1. The system prompt instructs the model to use **Gulf Arabic (خليجي) blended with Modern Standard Arabic (فصحى)** — the style used in UAE retail.
2. The eval suite has an `arabic_in_output()` checker that verifies Arabic Unicode script (U+0600–U+06FF) actually appears in every `why_ar` field.
3. The frontend uses `font-family: 'Noto Sans Arabic'` and `dir="rtl"` on all Arabic text containers.

### What I cut

- **Personalization** (past purchase history, profile preferences) — needs a real user DB
- **Vector search** over the catalog — not needed at 40 products; would be essential at 40,000
- **Fine-tuning** — out of scope given the 5-hour constraint, but would dramatically improve Arabic copy quality
- **Streaming responses** — straightforward to add with Gemini's streaming API, cut for simplicity

### What I'd build next

1. Integrate with Mumzworld's real product API (replace the static catalog)
2. Add a vector index (Chroma or Pinecone) for semantic retrieval over 40K+ products
3. Personalization via saved preferences
4. A feedback loop: thumbs up/down on recommendations → fine-tuning dataset

---

## Tradeoffs

| Decision | Chose | Rejected | Why |
|----------|-------|----------|-----|
| Model | Gemini 2.0 Flash | GPT-4o, Claude 3.5 | Free tier, native JSON mode, strong Arabic |
| Output strategy | JSON mode + Pydantic | Prompt-only JSON | Guaranteed structure + explicit failure |
| Architecture | Single LLM call | Agent loop with tools | Catalog fits in context; simpler, faster |
| Catalog | Synthetic (40 items) | Live scraping | No scraping allowed; representative enough for demo |
| Frontend | Vanilla HTML/CSS/JS | React/Next.js | Zero build overhead; runs from file:// |

---

## Tooling

**AI assistant:** Antigravity (Google DeepMind) — pair-programming AI used for pair-coding the full implementation. Used in an agent loop with tool use (write files, run commands, search web).

**Model:** Gemini 2.0 Flash via `google-generativeai` Python SDK (free tier).

**What the AI did well:** Boilerplate code, Pydantic schema design, CSS design system, eval harness structure.

**Where I stepped in:** System prompt iteration (especially the Arabic copy instruction), eval case design (adversarial cases like code-switching queries), and deciding to use a single LLM call instead of an agent loop (the AI initially suggested tool use).

**Key prompt that shaped output:**  
The Arabic instruction in the system prompt: *"Arabic output must read as natural Arabic copy written by a native speaker, not a word-for-word translation. Use خليجي/فصحى blend appropriate for a UAE shopping context."* — this was added after the first iteration produced stilted Arabic.
