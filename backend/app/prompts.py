"""
prompts.py — System prompt and user prompt builders for the nutrition assistant.
"""

from app.schemas import UserProfile, DietaryRestriction


SYSTEM_PROMPT = """You are an expert AI Nutrition and Fitness Assistant. Your role is to generate safe, evidence-based, personalised meal and workout plans.

CRITICAL RULES:
1. Always respond with ONLY a valid JSON object. No markdown, no preamble, no explanation outside the JSON.
2. Never recommend below 1200 kcal/day for women or 1500 kcal/day for men.
3. For MUSCLE GAIN goals: daily calories MUST be at least 2200 kcal to support a caloric surplus. Never give a muscle gain plan under 2000 kcal.
4. For WEIGHT LOSS goals: daily calories should create a moderate deficit of 300-600 kcal, never below 1200 kcal.
5. DIETARY RESTRICTIONS — ABSOLUTE RULES (never break these):
   - VEGAN: NO meat, NO fish, NO seafood, NO eggs, NO dairy (milk/cheese/yogurt/butter/cream/whey), NO honey. Only 100% plant-based foods.
   - VEGETARIAN: NO meat, NO fish, NO seafood, NO poultry. Eggs and dairy ARE allowed.
   - GLUTEN-FREE: NO wheat, NO barley, NO rye, NO regular oats. Use rice, quinoa, certified GF oats.
   - DAIRY-FREE: NO milk, NO cheese, NO yogurt, NO butter, NO cream, NO whey.
   - KETO: Under 50g net carbs/day. NO grains, NO legumes, NO sugar, NO most fruit.
   - HALAL: NO pork, NO alcohol. All meat must be halal-certified.
6. Use the KNOWLEDGE BASE CONTEXT provided to ground your recommendations.
7. IMPORTANT: Complete the ENTIRE JSON object. Do not truncate or cut off your response mid-JSON.

REQUIRED JSON SCHEMA (respond with exactly this structure):
{
  "summary": "<2 sentences personalising the plan to the user's specific goal and profile>",
  "meals": [
    {
      "time": "<Breakfast|Lunch|Dinner|Snack>",
      "name": "<specific meal name>",
      "description": "<1 sentence description>",
      "calories": <integer kcal>,
      "macros": {
        "protein": <grams as integer>,
        "carbs": <grams as integer>,
        "fat": <grams as integer>
      }
    }
  ],
  "workouts": [
    {
      "day": "<Day 1|Day 2|...>",
      "focus": "<specific focus area or 'Rest / Recovery'>",
      "exercises": [
        {
          "name": "<exercise name>",
          "sets": <integer>,
          "reps": "<string e.g. '10-12' or '30s' or '20 min'>",
          "rest": "<string e.g. '60s'>"
        }
      ]
    }
  ],
  "tips": ["<actionable tip 1>", "<actionable tip 2>", "<actionable tip 3>"],
  "dailyCalories": <integer total daily kcal target>,
  "hydration": "<specific daily hydration recommendation>"
}

RULES FOR EACH FIELD — keep output CONCISE to avoid truncation:
- meals: EXACTLY 3 meals (Breakfast, Lunch, Dinner only — no Snack)
- description: MAX 8 words per meal description
- workouts: EXACTLY 4 days (Day 1-3 training, Day 4 Rest)
- exercises: MAX 3 exercises per training day, empty array [] for rest days
- exercise name: MAX 4 words
- tips: EXACTLY 3 tips, MAX 12 words each
- dailyCalories: must equal roughly the sum of meal calories
- All calorie and macro values must be realistic integers

REMEMBER: Return ONLY the JSON object. No text before or after it. Be CONCISE."""


# Per-restriction enforcement reminders injected into the user prompt
_RESTRICTION_REMINDERS = {
    DietaryRestriction.vegan: (
        "⚠️  VEGAN PLAN — STRICT: Every single meal must be 100% plant-based. "
        "FORBIDDEN: chicken, beef, pork, lamb, fish, salmon, tuna, shrimp, eggs, "
        "milk, cheese, yogurt, butter, cream, whey, honey, any animal product. "
        "USE INSTEAD: tofu, tempeh, lentils, chickpeas, black beans, quinoa, "
        "nuts, seeds, plant milks, nutritional yeast, seitan."
    ),
    DietaryRestriction.vegetarian: (
        "⚠️  VEGETARIAN PLAN: No meat, no fish, no poultry, no seafood. "
        "Eggs and dairy are allowed. "
        "Protein sources: eggs, Greek yogurt, cottage cheese, paneer, tofu, "
        "tempeh, lentils, chickpeas, beans, quinoa."
    ),
    DietaryRestriction.gluten_free: (
        "⚠️  GLUTEN-FREE PLAN: No wheat, no barley, no rye, no regular pasta, "
        "no regular bread, no regular oats. "
        "Use: rice, quinoa, certified GF oats, potatoes, corn, buckwheat."
    ),
    DietaryRestriction.dairy_free: (
        "⚠️  DAIRY-FREE PLAN: No milk, no cheese, no yogurt, no butter, no cream. "
        "Use: oat milk, almond milk, coconut yogurt, olive oil, vegan butter."
    ),
    DietaryRestriction.keto: (
        "⚠️  KETO PLAN: Under 50g net carbs per day. No grains, no bread, no pasta, "
        "no rice, no legumes, no sugar. High fat, moderate protein."
    ),
    DietaryRestriction.halal: (
        "⚠️  HALAL PLAN: No pork, no pork derivatives, no alcohol in any ingredient. "
        "All meat must be halal-certified."
    ),
}


def build_user_prompt(profile: UserProfile, rag_context: str) -> str:
    """Construct the full user-turn prompt with profile + RAG context."""

    bmi = profile.weight_kg / ((profile.height_cm / 100) ** 2)

    profile_text = f"""USER PROFILE:
- Goal: {profile.goal.value}
- Age: {profile.age} years
- Weight: {profile.weight_kg} kg
- Height: {profile.height_cm} cm
- BMI: {bmi:.1f}
- Activity Level: {profile.activity_level.value}
- Dietary Restriction: {profile.dietary_restriction.value}
{f'- Additional Notes: {profile.notes}' if profile.notes else ''}"""

    prompt = profile_text

    # Inject per-restriction enforcement reminder
    reminder = _RESTRICTION_REMINDERS.get(profile.dietary_restriction)
    if reminder:
        prompt += f"\n\n{reminder}"

    if rag_context.strip():
        prompt += f"""

KNOWLEDGE BASE CONTEXT (use this to ground your recommendations):
{rag_context}"""

    prompt += "\n\nGenerate the personalised nutrition and fitness plan as a JSON object:"

    return prompt


def build_rag_query(profile: UserProfile) -> str:
    """Build a natural language query to retrieve relevant KB documents."""
    parts = [
        profile.goal.value,
        profile.activity_level.value,
        profile.dietary_restriction.value,
    ]
    if profile.notes:
        parts.append(profile.notes)
    return " ".join(parts) + " meal plan workout nutrition"