import sys, os
sys.path.insert(0, '/home/claude/nutrition-assistant/backend')
os.chdir('/home/claude/nutrition-assistant/backend')

from app.config  import settings
from app.schemas import UserProfile, Goal, ActivityLevel, DietaryRestriction
from app.prompts import build_user_prompt, build_rag_query, SYSTEM_PROMPT
from app.rag     import rag_store
from app.generate import _parse_plan
import json

print("=== PHASE 2 TESTS ===\n")

# 1. RAG ingestion
print("1. RAG Ingestion")
rag_store.reset()
count = rag_store.ingest()
print(f"   Docs ingested : {count}")
assert count > 0
print(f"   Collection    : {rag_store.count()} docs in ChromaDB ✅")

# 2. RAG retrieval
print("\n2. RAG Retrieval")
ctx = rag_store.retrieve("weight loss sedentary meal plan", n_results=3)
assert ctx, "RAG returned empty context"
print(f"   Query result  : {ctx.splitlines()[0][:70]}... ✅")
ctx2 = rag_store.retrieve("vegetarian muscle gain workout", n_results=3)
assert ctx2
print(f"   Muscle query  : {ctx2.splitlines()[0][:70]}... ✅")

# 3. Prompt builders
print("\n3. Prompt Builders")
profile = UserProfile(
    goal=Goal.weight_loss, age=28, weight_kg=75,
    height_cm=165, activity_level=ActivityLevel.sedentary,
    dietary_restriction=DietaryRestriction.none
)
query = build_rag_query(profile)
assert "Weight Loss" in query
print(f"   RAG query     : {query!r} ✅")
prompt = build_user_prompt(profile, "some context")
assert "28 years" in prompt and "Weight Loss" in prompt and "BMI" in prompt
print(f"   Prompt built  : {len(prompt)} chars, system: {len(SYSTEM_PROMPT)} chars ✅")

# 4. JSON parser
print("\n4. JSON Parser (_parse_plan)")
valid_plan = {
    "summary": "Test plan for weight loss.",
    "meals": [
        {"time":"Breakfast","name":"Oats","description":"Healthy oats","calories":350,"macros":{"protein":12,"carbs":60,"fat":8}},
        {"time":"Lunch","name":"Salad","description":"Green salad","calories":480,"macros":{"protein":35,"carbs":30,"fat":18}},
        {"time":"Dinner","name":"Salmon","description":"Baked salmon","calories":520,"macros":{"protein":40,"carbs":35,"fat":22}},
    ],
    "workouts": [
        {"day":"Day 1","focus":"Full Body","exercises":[{"name":"Squats","sets":3,"reps":"15","rest":"60s"}]},
        {"day":"Day 2","focus":"Cardio","exercises":[{"name":"Walk","sets":1,"reps":"30 min","rest":"N/A"}]},
        {"day":"Day 3","focus":"Rest / Recovery","exercises":[]},
    ],
    "tips": ["Drink more water","Sleep 8 hours","Track calories"],
    "dailyCalories": 1380,
    "hydration": "2.2L per day"
}

plan = _parse_plan(json.dumps(valid_plan))
print(f"   Clean JSON    : ✅  {len(plan.meals)} meals, {len(plan.workouts)} workout days")

fenced = "```json\n" + json.dumps(valid_plan) + "\n```"
plan2 = _parse_plan(fenced)
print(f"   Fenced JSON   : ✅  markdown fences stripped correctly")

messy = "Here is your plan:\n\n" + json.dumps(valid_plan) + "\n\nEnjoy!"
plan3 = _parse_plan(messy)
print(f"   Messy JSON    : ✅  extra surrounding text stripped")

try:
    _parse_plan("not json at all")
    print("   Bad JSON      : ❌ should have raised")
except Exception:
    print("   Bad JSON      : ✅  invalid JSON correctly rejected")

# 5. Routes exist
print("\n5. API Routes")
from app.main import app
paths = [r.path for r in app.routes]
assert "/api/generate" in paths, f"/api/generate missing. routes={paths}"
assert "/health" in paths
print(f"   Routes        : {[p for p in paths if p not in ['/openapi.json','/docs','/docs/oauth2-redirect','/redoc']]} ✅")

print("\n=== ALL PHASE 2 TESTS PASSED ✅ ===")
