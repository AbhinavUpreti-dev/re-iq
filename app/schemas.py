"""Strict Pydantic data contracts for the RE-IQ maintenance triage engine."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

MAX_REQUEST_CHARS = 4000

Category = Literal[
    "HVAC",
    "Electrical",
    "Plumbing",
    "Elevators",
    "Fire & Life Safety",
    "Structural",
    "Cleaning & Housekeeping",
    "Security & Access",
    "Other",
]


class MaintenanceRequestInput(BaseModel):
    """Validated raw ticket text coming from email, WhatsApp, or the helpdesk."""

    text: str = Field(..., max_length=MAX_REQUEST_CHARS)

    @field_validator("text")
    @classmethod
    def text_must_not_be_blank(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("Maintenance request text must not be empty.")
        return stripped


class MaintenanceRequestAnalysis(BaseModel):
    """The 9-field operational payload extracted from one maintenance request.

    OpenAI strict mode requires every field to be present, so optional values are
    typed `str | None` with no default: the model must explicitly return null.
    """

    model_config = ConfigDict(extra="forbid")

    property_name: str | None = Field(
        ...,
        description=(
            "Exact building or business park name as written in the request "
            "(e.g. 'Meridian Business Park'). null if no property is named. Never guess."
        ),
    )
    location_detail: str | None = Field(
        ...,
        description=(
            "Floor, wing, zone, or room inside the property (e.g. '7th floor', "
            "'between floors 11 and 12'). null if not stated. Vague references such as "
            "'near the pantry' without a floor or wing still count as stated, but must be "
            "flagged in missing_information."
        ),
    )
    asset: str | None = Field(
        ...,
        description=(
            "Specific equipment or system that failed (e.g. 'Central air conditioning system', "
            "'Passenger lift #3'). null if not identifiable from the text."
        ),
    )
    category: Category = Field(
        ...,
        description="The single best-fit maintenance category for the fault.",
    )
    issue_summary: str = Field(
        ...,
        description="One crisp technical sentence describing what is broken. Only stated facts.",
    )
    impact_summary: str = Field(
        ...,
        description=(
            "Operational blast radius as stated (people affected, safety risk, business disruption), "
            "e.g. '120 employees affected'. Use exactly 'Unknown impact' if the text gives no impact."
        ),
    )
    urgency_indicators: list[str] = Field(
        ...,
        description=(
            "Short phrases quoted or closely paraphrased from the text that signal danger or priority "
            "(e.g. '120 employees affected', 'reported yesterday', 'two visitors trapped'). "
            "Empty list if none."
        ),
    )
    missing_information: list[str] = Field(
        ...,
        description=(
            "Facts a facility manager still needs before dispatching a technician, e.g. "
            "'Building/property name', 'Exact floor/wing/zone', 'Asset tag or equipment ID', "
            "'On-site reporter contact'. Empty list if nothing important is missing."
        ),
    )
    needs_clarification: bool = Field(
        ...,
        description=(
            "true ONLY if the property name, the location inside the property, or the core fault "
            "is missing or ambiguous. Do NOT set true merely because a contact number or asset tag "
            "is missing when property, location and fault are all clear."
        ),
    )
