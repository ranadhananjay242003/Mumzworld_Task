"""
Pydantic models for MumzMatch — structured output validation.

Schema is intentionally strict: every field is typed, optional fields are
explicit, and the validator rejects hallucinated confidence values.
"""

from __future__ import annotations

from typing import Literal, Optional
from pydantic import BaseModel, Field, field_validator, model_validator


class GiftProduct(BaseModel):
    """A single gift recommendation with bilingual content."""

    product_id: str = Field(..., description="Unique ID from product catalog")
    name_en: str = Field(..., description="Product name in English")
    name_ar: str = Field(..., description="Product name in Arabic")
    price_aed: float = Field(..., ge=0, description="Price in AED")
    category: str = Field(..., description="Product category e.g. 'Feeding', 'Toys'")
    age_range: str = Field(..., description="Suitable age range e.g. '0-3 months'")
    why_en: str = Field(
        ...,
        min_length=20,
        description="Reason this fits the request, in English — must be grounded in query",
    )
    why_ar: str = Field(
        ...,
        min_length=20,
        description="Reason this fits the request, in Arabic — must read as native copy",
    )
    confidence: float = Field(
        ..., ge=0.0, le=1.0, description="Model confidence 0–1"
    )

    @field_validator("price_aed")
    @classmethod
    def price_must_be_positive(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("price_aed must be > 0")
        return round(v, 2)


class GiftFinderResponse(BaseModel):
    """Top-level structured response from the gift-finder agent."""

    query_understood_en: str = Field(
        ..., description="Agent restatement of the query in English"
    )
    query_understood_ar: str = Field(
        ..., description="Agent restatement of the query in Arabic"
    )
    budget_aed: Optional[float] = Field(
        None, ge=0, description="Extracted budget from query; null if not specified"
    )
    recipient_age_months: Optional[float] = Field(
        None, ge=0, description="Extracted child age in months; null if not specified"
    )
    recommendations: list[GiftProduct] = Field(
        ..., min_length=1, max_length=5, description="1–5 gift picks"
    )
    caveat_en: Optional[str] = Field(
        None,
        description="Uncertainty or scope note in English; null if fully confident",
    )
    caveat_ar: Optional[str] = Field(
        None,
        description="Uncertainty or scope note in Arabic; null if fully confident",
    )
    refused: bool = Field(
        False,
        description="True when the query is out of scope and no recommendations are given",
    )
    refusal_reason_en: Optional[str] = Field(
        None, description="Why the agent refused, in English; null if not refused"
    )
    refusal_reason_ar: Optional[str] = Field(
        None, description="Why the agent refused, in Arabic; null if not refused"
    )

    @model_validator(mode="after")
    def refused_requires_no_recommendations(self) -> "GiftFinderResponse":
        if self.refused and self.recommendations:
            raise ValueError(
                "When refused=true, recommendations must be empty"
            )
        if self.refused and not self.refusal_reason_en:
            raise ValueError(
                "When refused=true, refusal_reason_en must be provided"
            )
        return self

    @model_validator(mode="after")
    def recommendations_respect_budget(self) -> "GiftFinderResponse":
        """Soft-validate: all recommendations should be within budget (if stated)."""
        if self.budget_aed is not None:
            over = [
                r for r in self.recommendations if r.price_aed > self.budget_aed * 1.15
            ]
            if over:
                names = [r.name_en for r in over]
                raise ValueError(
                    f"Recommendations exceed stated budget by >15%: {names}"
                )
        return self


class GiftFinderRequest(BaseModel):
    """Incoming request from the frontend."""

    query: str = Field(
        ..., min_length=5, max_length=500, description="Natural language gift query"
    )
    language: Literal["en", "ar", "auto"] = Field(
        "auto", description="Preferred response language; auto = detect from query"
    )
