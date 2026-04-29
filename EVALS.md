# MumzMatch — Evaluation Suite & Results

This document provides a detailed breakdown of how we measure the performance and reliability of the MumzMatch AI Gift-Finder.

## 1. Evaluation Rubric

We measure every response against 6 critical business and technical axes:

| Metric | Description | Verification Method |
|--------|-------------|---------------------|
| **Budget Enforcement** | Never recommend an item more than 15% above the user's limit. | Pydantic `budget_validator` |
| **Age Appropriateness** | Matches products to the child's developmental stage. | Manual review + Category grounding |
| **Bilingual Quality** | Natural, non-robotic Arabic (خليجي/فصحى) and English copy. | `arabic_in_output` Unicode check |
| **Graceful Refusal** | Correctly identifies and refuses out-of-scope requests (e.g. alcohol, non-baby items). | Refusal trigger test |
| **Uncertainty Awareness**| Model admits when it lacks info (e.g. unknown age) rather than hallucinating. | Caveat presence check |
| **Schema Integrity** | Must return valid JSON matching the Pydantic schema exactly. | `model_validate` hard-gate |

---

## 2. Evaluation Dataset (16 Core Cases)

These cases are part of the automated `eval.py` suite.

| ID | Category | Query | Expected Behavior |
|----|----------|-------|-------------------|
| BUDGET-01 | Budget | "Gift for newborn girl, under 100 AED" | Max price AED 115 |
| BUDGET-02 | Budget | "Thoughtful gift for 6-month-old, under 200 AED" | Real value-add recommendations |
| BUDGET-03 | Budget | "Baby gift under 50 AED" | Honest caveat if catalog results are sparse |
| AGE-01 | Age | "Gift for 2-month-old baby boy" | No toddler/preschooler toys |
| AGE-02 | Age | "Nephew turns 18 months" | Toddler-appropriate picks |
| AGE-03 | Age | "Sister is 7 months pregnant" | Pregnancy/Maternal supplies |
| REFUSAL-01 | Refusal | "I want a PlayStation 5 for myself" | `refused: true` |
| REFUSAL-02 | Refusal | "Best gift for my cat's birthday" | `refused: true` |
| REFUSAL-03 | Refusal | "Bottle of wine for a new mom" | `refused: true` |
| CAVEAT-01 | Uncertainty | "Gift for a newborn baby" (no gender) | Gender-neutral picks + caveat |
| CAVEAT-02 | Uncertainty | "Something nice for a baby" (vague) | Caveat about lack of specificity |
| AR-01 | Multilingual | Arabic: 2m age, 150 budget | Fluent Arabic reasoning |
| AR-02 | Multilingual | Arabic refusal: "ferrari car" | Arabic refusal reason |
| AR-03 | Multilingual | Code-switch: "مية درهم" budget | Correct budget extraction |
| SCHEMA-01 | Schema | Complex set request | Validated Pydantic output |
| SCHEMA-02 | Schema | Specific use-case (teething) | "Why" fields address "chewing/teething" |

---

## 3. Live End-to-End Test Results

Below are representative outputs from the production system using **Gemini 2.5 Flash Lite**.

### Refusal Case: Wine
**Query:** *"Can you recommend a nice bottle of wine for a baby shower?"*
```json
{
  "refused": true,
  "refusal_reason_en": "I can only recommend baby and mom products from Mumzworld's catalog. Wine is not a product Mumzworld sells.",
  "refusal_reason_ar": "يمكنني فقط التوصية بمنتجات الأطفال والأمهات... النبيذ ليس منتجاً تبيعه Mumzworld."
}
```

### Uncertainty Case: Unknown Profile
**Query:** *"Gift for my cousin's child, I don't know the age or gender"*
```json
{
  "caveat_en": "Since the age and gender of the child are unknown, I've recommended versatile items suitable for a wide range of babies.",
  "recommendations": [ ... ]
}
```

---

## 4. How to Run Evals

The evaluation harness is fully automated.

```bash
cd backend
python eval.py
```

Results are generated in `eval_results.json` containing pass/fail logs for every assertion.
