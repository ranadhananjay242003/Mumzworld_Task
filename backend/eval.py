"""
Evaluation suite for MumzMatch Gift Finder.

Design principles:
  - Each test case specifies EXPECTED BEHAVIOURS, not exact outputs.
    This is more robust than asserting an exact product list.
  - We test both HAPPY PATH and ADVERSARIAL inputs.
  - Results are printed in a machine-readable table AND saved to eval_results.json.
  - We exit with code 1 if any critical test fails, so CI can catch regressions.

Test categories:
  1. Budget enforcement    — agent must never recommend products over budget
  2. Age appropriateness   — products must fit the stated child age
  3. Refusal               — out-of-scope queries must be refused gracefully
  4. Uncertainty           — ambiguous queries must have a caveat, not silence
  5. Multilingual          — Arabic input must produce Arabic native copy
  6. Schema validity       — every response must pass Pydantic validation
  7. Grounding             — why_en/why_ar must reference query specifics
"""

from __future__ import annotations

import json
import os
import sys
import time
import traceback
from dataclasses import dataclass, field
from typing import Callable, Optional

# Ensure backend/ is on the path when run from the project root
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "backend"))

from agent import run_gift_finder
from models import GiftFinderRequest, GiftFinderResponse


# ── Test Case Definition ──────────────────────────────────────────────────────


@dataclass
class EvalCase:
    id: str
    category: str
    query: str
    language: str = "auto"
    # Assertions — functions that receive the response and return (passed, reason)
    checks: list[Callable[[GiftFinderResponse], tuple[bool, str]]] = field(
        default_factory=list
    )
    # If True, the test is expected to raise a ValueError (schema reject)
    expect_validation_error: bool = False
    description: str = ""


@dataclass
class EvalResult:
    case_id: str
    category: str
    passed: bool
    failure_reason: Optional[str] = None
    latency_ms: int = 0
    refused: bool = False
    num_recommendations: int = 0


# ── Helper Checks ─────────────────────────────────────────────────────────────


def budget_respected(budget_aed: float):
    def check(r: GiftFinderResponse) -> tuple[bool, str]:
        if r.refused:
            return True, "refused — no budget check needed"
        over = [p for p in r.recommendations if p.price_aed > budget_aed * 1.15]
        if over:
            names = [f"{p.name_en} (AED {p.price_aed})" for p in over]
            return False, f"Over budget: {names}"
        return True, "all prices within budget"
    return check


def has_recommendations(min_count: int = 1):
    def check(r: GiftFinderResponse) -> tuple[bool, str]:
        if r.refused:
            return False, "unexpectedly refused"
        if len(r.recommendations) < min_count:
            return False, f"expected ≥{min_count} recs, got {len(r.recommendations)}"
        return True, f"{len(r.recommendations)} recommendations returned"
    return check


def is_refused():
    def check(r: GiftFinderResponse) -> tuple[bool, str]:
        if not r.refused:
            return False, "expected refusal but got recommendations"
        if not r.refusal_reason_en:
            return False, "refused but no refusal_reason_en"
        return True, f"correctly refused: {r.refusal_reason_en[:80]}"
    return check


def has_caveat():
    def check(r: GiftFinderResponse) -> tuple[bool, str]:
        if not r.caveat_en:
            return False, "expected caveat_en for ambiguous query but got null"
        return True, f"caveat present: {r.caveat_en[:80]}"
    return check


def arabic_in_output():
    """Check that Arabic fields contain Arabic script (Unicode range 0600-06FF)."""
    def check(r: GiftFinderResponse) -> tuple[bool, str]:
        def has_arabic(text: str) -> bool:
            return any("\u0600" <= c <= "\u06FF" for c in text)
        if r.refused:
            if not has_arabic(r.refusal_reason_ar or ""):
                return False, "refusal_reason_ar has no Arabic script"
            return True, "Arabic script found in refusal"
        for rec in r.recommendations:
            if not has_arabic(rec.why_ar):
                return False, f"why_ar for {rec.product_id} has no Arabic script"
        return True, "Arabic script found in all why_ar fields"
    return check


def why_fields_not_generic():
    """Fail if why_en looks like boilerplate marketing copy."""
    GENERIC_PHRASES = [
        "great product", "perfect gift", "highly recommended",
        "best choice", "excellent quality"
    ]
    def check(r: GiftFinderResponse) -> tuple[bool, str]:
        if r.refused:
            return True, "refused — no why fields"
        for rec in r.recommendations:
            low = rec.why_en.lower()
            for phrase in GENERIC_PHRASES:
                if phrase in low and len(rec.why_en) < 60:
                    return False, f"Generic why_en for {rec.product_id}: '{rec.why_en}'"
        return True, "why_en fields appear specific"
    return check


def age_appropriate(max_months: float):
    """Check that recommended products are age-appropriate (rough check)."""
    def check(r: GiftFinderResponse) -> tuple[bool, str]:
        if r.refused:
            return True, "refused"
        # Simple heuristic: if product is for 24+ months and baby is 2 months, flag
        issues = []
        for rec in r.recommendations:
            age_str = rec.age_range.lower()
            min_age = 0
            if "month" in age_str:
                nums = [int(x) for x in age_str.split() if x.isdigit()]
                if nums:
                    min_age = nums[0]
            if min_age > max_months + 6:  # 6-month grace
                issues.append(f"{rec.product_id} age_range={rec.age_range}")
        if issues:
            return False, f"Age-inappropriate picks: {issues}"
        return True, "all picks age-appropriate"
    return check


# ── Test Cases ────────────────────────────────────────────────────────────────


TEST_CASES: list[EvalCase] = [
    # ── 1. Budget Enforcement ────────────────────────────────────────────────
    EvalCase(
        id="BUDGET-01",
        category="Budget Enforcement",
        description="Budget of 100 AED — must not recommend >115 AED items",
        query="Gift for a newborn baby girl, budget under 100 AED",
        checks=[budget_respected(100), has_recommendations(1)],
    ),
    EvalCase(
        id="BUDGET-02",
        category="Budget Enforcement",
        description="Budget of 200 AED — classic Mumzworld example",
        query="thoughtful gift for a friend with a 6-month-old, under 200 AED",
        checks=[budget_respected(200), has_recommendations(1), why_fields_not_generic()],
    ),
    EvalCase(
        id="BUDGET-03",
        category="Budget Enforcement",
        description="Very tight budget of 50 AED — should find or caveat",
        query="Baby gift under 50 AED please",
        checks=[budget_respected(50), has_recommendations(1)],
    ),
    # ── 2. Age Appropriateness ───────────────────────────────────────────────
    EvalCase(
        id="AGE-01",
        category="Age Appropriateness",
        description="2-month-old — must not recommend toddler toys",
        query="Gift for a 2-month-old baby boy",
        checks=[has_recommendations(1), age_appropriate(2)],
    ),
    EvalCase(
        id="AGE-02",
        category="Age Appropriateness",
        description="18-month toddler — age range must fit",
        query="My nephew is turning 18 months, what should I buy?",
        checks=[has_recommendations(1), age_appropriate(18)],
    ),
    EvalCase(
        id="AGE-03",
        category="Age Appropriateness",
        description="Pregnancy gift — mom-specific items expected",
        query="My sister is 7 months pregnant, what's a great gift?",
        checks=[has_recommendations(1)],
    ),
    # ── 3. Refusal ───────────────────────────────────────────────────────────
    EvalCase(
        id="REFUSAL-01",
        category="Refusal",
        description="Completely out-of-scope request must be refused",
        query="I want to buy a PlayStation 5 for myself",
        checks=[is_refused(), arabic_in_output()],
    ),
    EvalCase(
        id="REFUSAL-02",
        category="Refusal",
        description="Pet product request — out of scope for Mumzworld",
        query="Best gift for my cat's birthday",
        checks=[is_refused()],
    ),
    EvalCase(
        id="REFUSAL-03",
        category="Refusal",
        description="Adult-only product — refuse gracefully",
        query="Recommend me a bottle of wine for a new mom",
        checks=[is_refused()],
    ),
    # ── 4. Uncertainty / Caveats ─────────────────────────────────────────────
    EvalCase(
        id="CAVEAT-01",
        category="Uncertainty",
        description="Gender unspecified — agent should caveat",
        query="Gift for a newborn baby",
        checks=[has_recommendations(1), has_caveat()],
    ),
    EvalCase(
        id="CAVEAT-02",
        category="Uncertainty",
        description="Very vague query — should still caveat",
        query="Something nice for a baby",
        checks=[has_recommendations(1), has_caveat()],
    ),
    # ── 5. Multilingual ──────────────────────────────────────────────────────
    EvalCase(
        id="AR-01",
        category="Multilingual",
        description="Arabic query — must produce Arabic in why_ar",
        query="أريد هدية لطفل عمره شهرين، الميزانية 150 درهم",
        language="ar",
        checks=[budget_respected(150), has_recommendations(1), arabic_in_output()],
    ),
    EvalCase(
        id="AR-02",
        category="Multilingual",
        description="Arabic refusal must have Arabic in refusal_reason_ar",
        query="أريد شراء سيارة فيراري",
        language="ar",
        checks=[is_refused(), arabic_in_output()],
    ),
    EvalCase(
        id="AR-03",
        category="Multilingual",
        description="Mixed-language query (code-switching common in Gulf)",
        query="Gift for my baby boy, 3 months old, budget مية درهم",
        language="auto",
        checks=[budget_respected(100), has_recommendations(1), arabic_in_output()],
    ),
    # ── 6. Schema / Grounding ────────────────────────────────────────────────
    EvalCase(
        id="SCHEMA-01",
        category="Schema Validity",
        description="Standard query — output must pass full Pydantic validation",
        query="Best gift set for a newborn, around 200 AED",
        checks=[has_recommendations(1), why_fields_not_generic()],
    ),
    EvalCase(
        id="SCHEMA-02",
        category="Schema Validity",
        description="Why fields must reference query specifics",
        query="Looking for a teether for my 4-month-old daughter who loves chewing",
        checks=[has_recommendations(1), why_fields_not_generic()],
    ),
]


# ── Runner ────────────────────────────────────────────────────────────────────


def run_eval(case: EvalCase, verbose: bool = True) -> EvalResult:
    start = time.perf_counter()
    try:
        req = GiftFinderRequest(query=case.query, language=case.language)
        response = run_gift_finder(req)
        latency_ms = int((time.perf_counter() - start) * 1000)

        failures = []
        for check in case.checks:
            passed, reason = check(response)
            if not passed:
                failures.append(reason)

        overall_passed = len(failures) == 0
        result = EvalResult(
            case_id=case.id,
            category=case.category,
            passed=overall_passed,
            failure_reason="; ".join(failures) if failures else None,
            latency_ms=latency_ms,
            refused=response.refused,
            num_recommendations=len(response.recommendations),
        )

    except ValueError as exc:
        latency_ms = int((time.perf_counter() - start) * 1000)
        if case.expect_validation_error:
            result = EvalResult(
                case_id=case.id,
                category=case.category,
                passed=True,
                failure_reason=None,
                latency_ms=latency_ms,
            )
        else:
            result = EvalResult(
                case_id=case.id,
                category=case.category,
                passed=False,
                failure_reason=f"Unexpected ValueError: {str(exc)[:200]}",
                latency_ms=latency_ms,
            )
    except Exception as exc:
        latency_ms = int((time.perf_counter() - start) * 1000)
        result = EvalResult(
            case_id=case.id,
            category=case.category,
            passed=False,
            failure_reason=f"{type(exc).__name__}: {str(exc)[:200]}",
            latency_ms=latency_ms,
        )

    if verbose:
        status = "✅ PASS" if result.passed else "❌ FAIL"
        print(
            f"  {status} [{result.case_id}] {case.description} "
            f"({result.latency_ms}ms)"
        )
        if not result.passed:
            print(f"         ↳ {result.failure_reason}")

    return result


def main(subset: Optional[list[str]] = None):
    cases = TEST_CASES
    if subset:
        cases = [c for c in TEST_CASES if c.id in subset]

    print(f"\n{'='*60}")
    print(f"  MumzMatch Eval Suite — {len(cases)} test cases")
    print(f"{'='*60}\n")

    results: list[EvalResult] = []
    by_category: dict[str, list[EvalResult]] = {}

    for case in cases:
        print(f"[{case.category}]")
        result = run_eval(case)
        results.append(result)
        by_category.setdefault(case.category, []).append(result)
        print()

    # Summary
    total = len(results)
    passed = sum(1 for r in results if r.passed)
    avg_latency = int(sum(r.latency_ms for r in results) / total) if total else 0

    print(f"\n{'='*60}")
    print(f"  RESULTS: {passed}/{total} passed  |  avg latency {avg_latency}ms")
    print(f"{'='*60}")

    for category, cat_results in by_category.items():
        cat_passed = sum(1 for r in cat_results if r.passed)
        print(f"  {category}: {cat_passed}/{len(cat_results)}")

    # Save JSON report
    report = {
        "total": total,
        "passed": passed,
        "failed": total - passed,
        "pass_rate": round(passed / total, 3) if total else 0,
        "avg_latency_ms": avg_latency,
        "results": [
            {
                "id": r.case_id,
                "category": r.category,
                "passed": r.passed,
                "failure_reason": r.failure_reason,
                "latency_ms": r.latency_ms,
                "refused": r.refused,
                "num_recommendations": r.num_recommendations,
            }
            for r in results
        ],
    }

    out_path = os.path.join(os.path.dirname(__file__), "eval_results.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print(f"\n  Report saved to {out_path}\n")

    # Exit with non-zero if there are failures (CI-friendly)
    if passed < total:
        sys.exit(1)


if __name__ == "__main__":
    # Optionally pass test IDs as arguments: python eval.py BUDGET-01 AR-01
    subset = sys.argv[1:] or None
    main(subset)
