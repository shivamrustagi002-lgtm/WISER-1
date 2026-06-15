from pydantic import BaseModel, Field
from typing import List, Optional
from enum import Enum

class BudgetTier(str, Enum):
    BUDGET = "budget"
    MID = "mid"
    LUXURY = "luxury"

class Pace(str, Enum):
    RELAXED = "relaxed"
    MODERATE = "moderate"
    PACKED = "packed"

class TripBrief(BaseModel):
    destination: str
    duration_days: int
    num_travelers: int
    budget_tier: BudgetTier
    interests: List[str] = Field(default_factory=list)
    pace: Pace
    dietary_needs: List[str] = Field(default_factory=list)
    notes: Optional[str] = None

class ItineraryBlock(BaseModel):
    activity: str
    location: str
    duration_minutes: int
    estimated_cost_inr: int
    short_notes: str

class DayPlan(BaseModel):
    day_number: int
    morning: ItineraryBlock
    afternoon: ItineraryBlock
    evening: ItineraryBlock

class FullItinerary(BaseModel):
    days: List[DayPlan]
