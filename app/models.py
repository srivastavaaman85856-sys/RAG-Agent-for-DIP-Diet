"""
Pydantic models for the DIP Diet RAG Agent.
"""
from __future__ import annotations
from datetime import datetime, timezone
from typing import List, Optional, Dict, Any
from enum import Enum
from pydantic import BaseModel, Field


# ─────────────────────────────────────────────
# Enums
# ─────────────────────────────────────────────

class DietGoal(str, Enum):
    WEIGHT_LOSS = "weight_loss"
    WEIGHT_GAIN = "weight_gain"
    MAINTENANCE = "maintenance"
    DETOX = "detox"
    DIABETES_MANAGEMENT = "diabetes_management"
    HEART_HEALTH = "heart_health"
    GUT_HEALTH = "gut_health"


class ActivityLevel(str, Enum):
    SEDENTARY = "sedentary"
    LIGHTLY_ACTIVE = "lightly_active"
    MODERATELY_ACTIVE = "moderately_active"
    VERY_ACTIVE = "very_active"


class MealType(str, Enum):
    BREAKFAST = "breakfast"
    MID_MORNING = "mid_morning"
    LUNCH = "lunch"
    EVENING_SNACK = "evening_snack"
    DINNER = "dinner"


# ─────────────────────────────────────────────
# User Profile
# ─────────────────────────────────────────────

class UserProfile(BaseModel):
    user_id: str = Field(..., description="Unique user identifier")
    name: str = Field(..., description="User's name")
    age: int = Field(..., ge=1, le=120, description="Age in years")
    gender: str = Field(..., description="Gender (male/female/other)")
    weight_kg: float = Field(..., gt=0, description="Weight in kilograms")
    height_cm: float = Field(..., gt=0, description="Height in centimeters")
    activity_level: ActivityLevel = Field(
        default=ActivityLevel.MODERATELY_ACTIVE
    )
    diet_goals: List[DietGoal] = Field(
        default=[DietGoal.MAINTENANCE]
    )
    medical_conditions: List[str] = Field(
        default=[], description="e.g. ['diabetes', 'hypertension']"
    )
    food_allergies: List[str] = Field(
        default=[], description="e.g. ['nuts', 'gluten']"
    )
    food_preferences: List[str] = Field(
        default=[], description="Preferred foods"
    )
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    @property
    def bmi(self) -> float:
        return round(self.weight_kg / ((self.height_cm / 100) ** 2), 1)

    @property
    def bmi_category(self) -> str:
        bmi = self.bmi
        if bmi < 18.5:
            return "Underweight"
        elif bmi < 25:
            return "Normal"
        elif bmi < 30:
            return "Overweight"
        return "Obese"


class UserProfileCreate(BaseModel):
    name: str
    age: int = Field(..., ge=1, le=120)
    gender: str
    weight_kg: float = Field(..., gt=0)
    height_cm: float = Field(..., gt=0)
    activity_level: ActivityLevel = ActivityLevel.MODERATELY_ACTIVE
    diet_goals: List[DietGoal] = [DietGoal.MAINTENANCE]
    medical_conditions: List[str] = []
    food_allergies: List[str] = []
    food_preferences: List[str] = []


class UserProfileUpdate(BaseModel):
    weight_kg: Optional[float] = None
    activity_level: Optional[ActivityLevel] = None
    diet_goals: Optional[List[DietGoal]] = None
    medical_conditions: Optional[List[str]] = None
    food_allergies: Optional[List[str]] = None
    food_preferences: Optional[List[str]] = None


# ─────────────────────────────────────────────
# Chat & RAG
# ─────────────────────────────────────────────

class ChatMessage(BaseModel):
    role: str = Field(..., description="'user' or 'assistant'")
    content: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ChatRequest(BaseModel):
    user_id: str
    message: str
    session_id: Optional[str] = None
    include_sources: bool = True


class SourceDocument(BaseModel):
    content: str
    source: str
    page: Optional[int] = None
    relevance_score: float


class ChatResponse(BaseModel):
    session_id: str
    message: str
    sources: List[SourceDocument] = []
    meal_suggestions: Optional[List[Dict[str, Any]]] = None
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


# ─────────────────────────────────────────────
# Meal Planning
# ─────────────────────────────────────────────

class NutritionInfo(BaseModel):
    calories: float = 0.0
    protein_g: float = 0.0
    carbs_g: float = 0.0
    fat_g: float = 0.0
    fiber_g: float = 0.0
    vitamins: Dict[str, str] = {}


class FoodItem(BaseModel):
    name: str
    quantity: str
    nutrition: NutritionInfo
    dip_approved: bool = True
    category: str = ""  # fruit, vegetable, grain, protein, etc.


class Meal(BaseModel):
    meal_type: MealType
    time: str
    foods: List[FoodItem]
    notes: str = ""

    @property
    def total_calories(self) -> float:
        return sum(f.nutrition.calories for f in self.foods)


class DailyMealPlan(BaseModel):
    date: str
    user_id: str
    meals: List[Meal]
    daily_tips: List[str] = []
    water_intake_target_liters: float = 3.0
    lifestyle_advice: str = ""

    @property
    def total_daily_calories(self) -> float:
        return sum(m.total_calories for m in self.meals)


class WeeklyMealPlan(BaseModel):
    user_id: str
    week_start: str
    days: List[DailyMealPlan]
    weekly_summary: str = ""
    shopping_list: List[str] = []


class MealPlanRequest(BaseModel):
    user_id: str
    num_days: int = Field(default=7, ge=1, le=30)
    special_requirements: Optional[str] = None


# ─────────────────────────────────────────────
# Document Ingestion
# ─────────────────────────────────────────────

class DocumentIngestRequest(BaseModel):
    source_type: str = Field(..., description="'file', 'url', or 'text'")
    source_path: Optional[str] = None
    text_content: Optional[str] = None
    metadata: Dict[str, Any] = {}


class IngestResponse(BaseModel):
    status: str
    documents_indexed: int
    message: str


# ─────────────────────────────────────────────
# Health Check
# ─────────────────────────────────────────────

class HealthCheckResponse(BaseModel):
    status: str
    version: str
    vector_store: str
    llm_service: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
