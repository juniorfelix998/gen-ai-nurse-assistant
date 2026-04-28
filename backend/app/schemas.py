from pydantic import BaseModel, Field
from typing import List, Optional
from enum import Enum


# ── Enums ──────────────────────────────────────────────────────────────────────

class Goal(str, Enum):
    weight_loss       = "Weight Loss"
    muscle_gain       = "Muscle Gain"
    general_wellness  = "General Wellness"
    athletic_performance = "Athletic Performance"
    endurance         = "Endurance"


class ActivityLevel(str, Enum):
    sedentary          = "Sedentary"
    lightly_active     = "Lightly Active"
    moderately_active  = "Moderately Active"
    very_active        = "Very Active"
    athlete            = "Athlete"


class DietaryRestriction(str, Enum):
    none         = "None"
    vegetarian   = "Vegetarian"
    vegan        = "Vegan"
    gluten_free  = "Gluten-Free"
    dairy_free   = "Dairy-Free"
    halal        = "Halal"
    keto         = "Keto"
    paleo        = "Paleo"


# ── Request ────────────────────────────────────────────────────────────────────

class UserProfile(BaseModel):
    goal: Goal
    age: int = Field(..., ge=13, le=100, description="Age in years")
    weight_kg: float = Field(..., gt=30, lt=300, description="Weight in kilograms")
    height_cm: float = Field(..., gt=100, lt=250, description="Height in centimetres")
    activity_level: ActivityLevel
    dietary_restriction: DietaryRestriction = DietaryRestriction.none
    notes: Optional[str] = Field(None, max_length=500, description="Additional notes or preferences")


# ── Response sub-models ────────────────────────────────────────────────────────

class Macros(BaseModel):
    protein: float = Field(..., description="Protein in grams")
    carbs: float   = Field(..., description="Carbohydrates in grams")
    fat: float     = Field(..., description="Fat in grams")


class Meal(BaseModel):
    time: str        = Field(..., description="Meal time e.g. Breakfast")
    name: str        = Field(..., description="Meal name")
    description: str = Field(..., description="Brief description")
    calories: int    = Field(..., description="Calories in kcal")
    macros: Macros


class Exercise(BaseModel):
    name: str  = Field(..., description="Exercise name")
    sets: int  = Field(..., description="Number of sets")
    reps: str  = Field(..., description="Reps or duration e.g. '10-12' or '30s'")
    rest: str  = Field(..., description="Rest period e.g. '60s'")


class WorkoutDay(BaseModel):
    day: str              = Field(..., description="e.g. Day 1")
    focus: str            = Field(..., description="e.g. Upper Body Strength")
    exercises: List[Exercise] = Field(default_factory=list)


class NutritionPlan(BaseModel):
    summary: str                  = Field(..., description="2-sentence personalised overview")
    meals: List[Meal]             = Field(..., min_length=3, max_length=6)
    workouts: List[WorkoutDay]    = Field(..., min_length=3, max_length=7)
    tips: List[str]               = Field(..., min_length=2, max_length=6)
    daily_calories: int           = Field(..., alias="dailyCalories")
    hydration: str                = Field(..., description="Hydration recommendation")

    model_config = {"populate_by_name": True}


# ── API wrappers ───────────────────────────────────────────────────────────────

class GenerateRequest(BaseModel):
    profile: UserProfile


class GenerateResponse(BaseModel):
    plan: NutritionPlan
    model: str
    tokens_used: Optional[int] = None


# ── Health check ───────────────────────────────────────────────────────────────

class HealthStatus(BaseModel):
    status: str
    version: str
    ollama_reachable: bool
    ollama_model: str
    message: str
