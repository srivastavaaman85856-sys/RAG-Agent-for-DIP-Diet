"""
Agentic Layer — Personalized DIP Diet Recommendations
Handles user profiles, personalized meal planning, and intelligent recommendations.
"""
from __future__ import annotations

import json
import uuid
from datetime import datetime, date, timedelta
from typing import List, Optional, Dict, Any

from loguru import logger

from app.models import (
    UserProfile, UserProfileCreate, UserProfileUpdate,
    DailyMealPlan, WeeklyMealPlan, MealPlanRequest,
    Meal, FoodItem, MealType, NutritionInfo, DietGoal, ActivityLevel
)
from app.vector_store import get_vector_store
from app.rag_engine import get_rag_engine


# ─────────────────────────────────────────────
# In-memory user store (replace with DB in prod)
# ─────────────────────────────────────────────
_user_store: Dict[str, UserProfile] = {}


# ─────────────────────────────────────────────
# Nutrition Database (simplified)
# ─────────────────────────────────────────────
FOOD_NUTRITION_DB: Dict[str, NutritionInfo] = {
    "banana": NutritionInfo(calories=89, protein_g=1.1, carbs_g=23, fat_g=0.3, fiber_g=2.6),
    "apple": NutritionInfo(calories=52, protein_g=0.3, carbs_g=14, fat_g=0.2, fiber_g=2.4),
    "orange": NutritionInfo(calories=47, protein_g=0.9, carbs_g=12, fat_g=0.1, fiber_g=2.4),
    "watermelon": NutritionInfo(calories=30, protein_g=0.6, carbs_g=7.6, fat_g=0.2, fiber_g=0.4),
    "papaya": NutritionInfo(calories=43, protein_g=0.5, carbs_g=11, fat_g=0.3, fiber_g=1.7),
    "mango": NutritionInfo(calories=60, protein_g=0.8, carbs_g=15, fat_g=0.4, fiber_g=1.6),
    "guava": NutritionInfo(calories=68, protein_g=2.6, carbs_g=14, fat_g=0.95, fiber_g=5.4),
    "cucumber": NutritionInfo(calories=15, protein_g=0.7, carbs_g=3.6, fat_g=0.1, fiber_g=0.5),
    "tomato": NutritionInfo(calories=18, protein_g=0.9, carbs_g=3.9, fat_g=0.2, fiber_g=1.2),
    "carrot": NutritionInfo(calories=41, protein_g=0.9, carbs_g=9.6, fat_g=0.2, fiber_g=2.8),
    "spinach": NutritionInfo(calories=23, protein_g=2.9, carbs_g=3.6, fat_g=0.4, fiber_g=2.2),
    "beetroot": NutritionInfo(calories=43, protein_g=1.6, carbs_g=9.6, fat_g=0.2, fiber_g=2.8),
    "broccoli": NutritionInfo(calories=34, protein_g=2.8, carbs_g=6.6, fat_g=0.4, fiber_g=2.6),
    "moong_dal": NutritionInfo(calories=105, protein_g=7.6, carbs_g=18, fat_g=0.4, fiber_g=4.1),
    "brown_rice": NutritionInfo(calories=216, protein_g=5, carbs_g=45, fat_g=1.8, fiber_g=3.5),
    "roti_whole_wheat": NutritionInfo(calories=70, protein_g=2.5, carbs_g=15, fat_g=0.5, fiber_g=2.1),
    "sprouts": NutritionInfo(calories=31, protein_g=3, carbs_g=5.9, fat_g=0.2, fiber_g=1.8),
    "amla": NutritionInfo(calories=44, protein_g=0.9, carbs_g=10, fat_g=0.6, fiber_g=4.3),
}


# ─────────────────────────────────────────────
# Meal Template Library
# ─────────────────────────────────────────────

BREAKFAST_TEMPLATES = {
    "standard": ["banana", "apple", "orange", "watermelon"],
    "diabetes": ["guava", "amla", "apple", "watermelon"],
    "weight_loss": ["watermelon", "papaya", "orange", "guava"],
    "heart_health": ["amla", "pomegranate", "orange", "apple"],
    "detox": ["amla", "papaya", "watermelon", "guava"],
}

LUNCH_RAW_TEMPLATES = {
    "standard": ["cucumber", "tomato", "carrot", "spinach"],
    "diabetes": ["cucumber", "beetroot", "broccoli", "spinach"],
    "weight_loss": ["cucumber", "spinach", "broccoli", "tomato"],
    "heart_health": ["beetroot", "spinach", "broccoli", "tomato"],
}

DINNER_TEMPLATES = {
    "standard": ["cucumber", "sprouts", "tomato"],
    "weight_loss": ["cucumber", "sprouts", "spinach"],
    "detox": ["cucumber", "sprouts", "broccoli"],
}


class PersonalizationAgent:
    """
    Intelligent agent that creates personalized DIP Diet recommendations
    based on user profiles, medical conditions, and goals.
    """

    def create_user_profile(self, data: UserProfileCreate) -> UserProfile:
        user_id = str(uuid.uuid4())
        profile = UserProfile(
            user_id=user_id,
            **data.model_dump(),
        )
        _user_store[user_id] = profile
        logger.info(f"Created user profile: {user_id} ({profile.name})")
        return profile

    def get_user_profile(self, user_id: str) -> Optional[UserProfile]:
        return _user_store.get(user_id)

    def update_user_profile(
        self, user_id: str, update: UserProfileUpdate
    ) -> Optional[UserProfile]:
        profile = _user_store.get(user_id)
        if not profile:
            return None

        update_data = update.model_dump(exclude_none=True)
        updated = profile.model_copy(update=update_data)
        _user_store[user_id] = updated
        return updated

    def list_users(self) -> List[UserProfile]:
        return list(_user_store.values())

    def generate_daily_meal_plan(
        self,
        user_id: str,
        target_date: Optional[str] = None,
        special_requirements: Optional[str] = None,
    ) -> DailyMealPlan:
        """Generate a personalized daily DIP Diet meal plan."""
        profile = self.get_user_profile(user_id)
        plan_date = target_date or date.today().isoformat()

        # Select template based on primary goal/condition
        template_key = self._select_template(profile)

        # Build meals
        breakfast = self._build_breakfast(template_key, profile)
        lunch = self._build_lunch(template_key, profile)
        dinner = self._build_dinner(template_key, profile)

        # Generate lifestyle tips
        tips = self._generate_tips(profile)
        lifestyle_advice = self._generate_lifestyle_advice(profile)

        plan = DailyMealPlan(
            date=plan_date,
            user_id=user_id,
            meals=[breakfast, lunch, dinner],
            daily_tips=tips,
            water_intake_target_liters=self._calc_water_intake(profile),
            lifestyle_advice=lifestyle_advice,
        )

        logger.info(
            f"Generated meal plan for user {user_id} on {plan_date} "
            f"(~{plan.total_daily_calories:.0f} kcal)"
        )
        return plan

    def generate_weekly_meal_plan(self, request: MealPlanRequest) -> WeeklyMealPlan:
        """Generate a personalized weekly DIP Diet meal plan."""
        profile = self.get_user_profile(request.user_id)
        days: List[DailyMealPlan] = []
        start = date.today()

        for i in range(request.num_days):
            day = start + timedelta(days=i)
            daily = self.generate_daily_meal_plan(
                user_id=request.user_id,
                target_date=day.isoformat(),
                special_requirements=request.special_requirements,
            )
            days.append(daily)

        shopping_list = self._generate_shopping_list(days)
        summary = self._generate_weekly_summary(profile, days)

        return WeeklyMealPlan(
            user_id=request.user_id,
            week_start=start.isoformat(),
            days=days,
            weekly_summary=summary,
            shopping_list=shopping_list,
        )

    def get_food_substitutions(
        self,
        food: str,
        profile: Optional[UserProfile] = None,
    ) -> Dict[str, Any]:
        """Suggest DIP-approved substitutions for a given food."""
        substitutions: Dict[str, List[str]] = {
            "white rice": ["brown rice", "red rice", "millet (bajra/jowar)", "quinoa"],
            "white bread": ["jowar roti", "bajra roti", "whole wheat roti"],
            "sugar": ["dates", "figs", "banana", "jaggery (in moderation)"],
            "milk": ["coconut milk", "almond milk (homemade)", "oat milk"],
            "paneer": ["tofu", "sprouted legumes", "soaked chana"],
            "chips/snacks": ["cucumber sticks", "roasted chana", "raw carrot sticks"],
            "tea/coffee": ["green tea", "tulsi tea", "ginger-lemon water", "coconut water"],
            "butter": ["avocado", "cold-pressed coconut oil (small amount)"],
            "maida": ["whole wheat flour", "almond flour", "oat flour"],
            "soft drink": ["coconut water", "fruit-infused water", "lassi (thin)"],
        }

        food_lower = food.lower().strip()
        subs = substitutions.get(food_lower)

        if not subs:
            # Fuzzy match
            for key in substitutions:
                if food_lower in key or key in food_lower:
                    subs = substitutions[key]
                    break

        if not subs:
            subs = [
                "Fresh seasonal fruits (for sweet cravings)",
                "Raw vegetables with lemon and rock salt (for salty cravings)",
                "Coconut water (for beverage cravings)",
                "Sprout salad (for snack cravings)",
            ]

        return {
            "original_food": food,
            "dip_approved_substitutions": subs,
            "tip": "All substitutions are DIP Diet approved and provide superior nutrition.",
        }

    # ─────────────────────────────────────────
    # Private helpers
    # ─────────────────────────────────────────

    def _select_template(self, profile: Optional[UserProfile]) -> str:
        if not profile:
            return "standard"
        if "diabetes" in profile.medical_conditions:
            return "diabetes"
        if DietGoal.WEIGHT_LOSS in profile.diet_goals:
            return "weight_loss"
        if DietGoal.HEART_HEALTH in profile.diet_goals or "hypertension" in profile.medical_conditions:
            return "heart_health"
        if DietGoal.DETOX in profile.diet_goals:
            return "detox"
        return "standard"

    def _build_breakfast(
        self, template: str, profile: Optional[UserProfile]
    ) -> Meal:
        fruit_names = BREAKFAST_TEMPLATES.get(template, BREAKFAST_TEMPLATES["standard"])
        foods = []
        for name in fruit_names:
            nut = FOOD_NUTRITION_DB.get(name, NutritionInfo(calories=60))
            foods.append(
                FoodItem(
                    name=name.replace("_", " ").title(),
                    quantity="1 medium / 1 cup",
                    nutrition=nut,
                    dip_approved=True,
                    category="fruit",
                )
            )
        return Meal(
            meal_type=MealType.BREAKFAST,
            time="07:00 - 08:00",
            foods=foods,
            notes="Eat fresh fruits only. No cooking. Eat mindfully.",
        )

    def _build_lunch(
        self, template: str, profile: Optional[UserProfile]
    ) -> Meal:
        raw_names = LUNCH_RAW_TEMPLATES.get(template, LUNCH_RAW_TEMPLATES["standard"])
        foods = []
        for name in raw_names:
            nut = FOOD_NUTRITION_DB.get(name, NutritionInfo(calories=30))
            foods.append(
                FoodItem(
                    name=name.replace("_", " ").title(),
                    quantity="1/2 cup raw",
                    nutrition=nut,
                    dip_approved=True,
                    category="vegetable",
                )
            )
        # Add cooked component
        cooked_nut = FOOD_NUTRITION_DB.get("moong_dal", NutritionInfo(calories=105))
        foods.append(
            FoodItem(
                name="Moong Dal",
                quantity="1 cup cooked",
                nutrition=cooked_nut,
                dip_approved=True,
                category="legume",
            )
        )
        rice_nut = FOOD_NUTRITION_DB.get("roti_whole_wheat", NutritionInfo(calories=70))
        foods.append(
            FoodItem(
                name="Whole Wheat Roti",
                quantity="1-2 pieces",
                nutrition=rice_nut,
                dip_approved=True,
                category="grain",
            )
        )
        return Meal(
            meal_type=MealType.LUNCH,
            time="12:00 - 13:00",
            foods=foods,
            notes="50% plate should be raw vegetables. Eat slowly, chew well.",
        )

    def _build_dinner(
        self, template: str, profile: Optional[UserProfile]
    ) -> Meal:
        raw_names = DINNER_TEMPLATES.get(template, DINNER_TEMPLATES["standard"])
        foods = []
        for name in raw_names:
            nut = FOOD_NUTRITION_DB.get(name, NutritionInfo(calories=20))
            foods.append(
                FoodItem(
                    name=name.replace("_", " ").title(),
                    quantity="1/2 cup",
                    nutrition=nut,
                    dip_approved=True,
                    category="vegetable",
                )
            )
        # Light cooked component
        foods.append(
            FoodItem(
                name="Moong Dal Soup",
                quantity="1 bowl",
                nutrition=NutritionInfo(calories=80, protein_g=5, carbs_g=12, fat_g=0.5),
                dip_approved=True,
                category="legume",
            )
        )
        return Meal(
            meal_type=MealType.DINNER,
            time="18:30 - 19:30",
            foods=foods,
            notes="Keep dinner light. Walk 15 min after. No food after 8 PM.",
        )

    def _generate_tips(self, profile: Optional[UserProfile]) -> List[str]:
        tips = [
            "Drink 2 glasses of warm water immediately after waking up.",
            "Follow the DIP Plate Formula: 50% raw at every lunch and dinner.",
            "Eat 4–6 fresh fruits only for breakfast — no cooked food.",
            "Walk 15–20 minutes after every meal.",
            "Sleep by 10 PM for optimal circadian rhythm alignment.",
        ]
        if profile:
            if "diabetes" in (profile.medical_conditions or []):
                tips.append("Monitor fasting blood glucose daily this week.")
                tips.append("Avoid high-GI fruits like mango/grapes until levels normalize.")
            if DietGoal.WEIGHT_LOSS in profile.diet_goals:
                tips.append("Add 30-minute morning walk BEFORE breakfast.")
                tips.append("Replace all refined grains with millets this week.")
            if profile.bmi > 25:
                tips.append("Start with light exercise — even 20 min walk counts!")
        return tips

    def _generate_lifestyle_advice(self, profile: Optional[UserProfile]) -> str:
        base = (
            "Follow the DIP Daily Routine: morning exercise → fruit breakfast → "
            "50/50 lunch → 50/50 light dinner → evening walk → 10 PM sleep. "
            "Drink 3 liters of water. No food after 8 PM."
        )
        if not profile:
            return base

        additions = []
        if profile.activity_level == ActivityLevel.SEDENTARY:
            additions.append(
                "Start with 10-minute walks twice daily and gradually increase."
            )
        if "hypertension" in (profile.medical_conditions or []):
            additions.append(
                "Include raw beetroot salad and hibiscus tea daily for blood pressure."
            )
        if DietGoal.DETOX in profile.diet_goals:
            additions.append(
                "Consider a 1-day fruit-only detox once weekly (Saturdays work well)."
            )

        return base + " " + " ".join(additions)

    def _calc_water_intake(self, profile: Optional[UserProfile]) -> float:
        if not profile:
            return 3.0
        base = 0.033 * profile.weight_kg
        if profile.activity_level in [ActivityLevel.VERY_ACTIVE, ActivityLevel.MODERATELY_ACTIVE]:
            base += 0.5
        return round(max(3.0, base), 1)

    def _generate_shopping_list(self, days: List[DailyMealPlan]) -> List[str]:
        food_set = set()
        for day in days:
            for meal in day.meals:
                for food in meal.foods:
                    food_set.add(food.name)
        return sorted(food_set)

    def _generate_weekly_summary(
        self, profile: Optional[UserProfile], days: List[DailyMealPlan]
    ) -> str:
        avg_cal = sum(d.total_daily_calories for d in days) / len(days) if days else 0
        name = profile.name if profile else "User"
        return (
            f"Weekly DIP Diet Plan for {name} — {len(days)} days. "
            f"Average daily nutrition: ~{avg_cal:.0f} kcal. "
            "Plan emphasizes raw fruits at breakfast and 50/50 raw+cooked plates at "
            "lunch and dinner. Follow water intake and lifestyle guidelines daily."
        )


# Singleton
_agent = PersonalizationAgent()


def get_personalization_agent() -> PersonalizationAgent:
    return _agent
