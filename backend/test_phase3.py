import sys, os, json
sys.path.insert(0, '/home/claude/nutrition-assistant/backend')
os.chdir('/home/claude/nutrition-assistant/backend')

print("=== PHASE 3 TESTS ===\n")

# 1. Backend imports
print("1. All backend modules import cleanly")
from app.config   import settings
from app.schemas  import UserProfile, Goal, ActivityLevel, DietaryRestriction, NutritionPlan
from app.rag      import rag_store
from app.prompts  import build_user_prompt, build_rag_query, SYSTEM_PROMPT
from app.generate import _parse_plan
from app.main     import app
print("   ✅ All imports OK")

# 2. Routes
print("\n2. All routes present")
paths = [r.path for r in app.routes]
required = ["/api/generate", "/api/generate/stream", "/health", "/health/ping", "/"]
for p in required:
    assert p in paths, f"Missing route: {p}"
    print(f"   ✅ {p}")

# 3. RAG startup
print("\n3. RAG knowledge base")
rag_store.reset()
n = rag_store.ingest()
assert n >= 20, f"Expected 20+ docs, got {n}"
print(f"   ✅ {n} documents ingested")
ctx = rag_store.retrieve("gluten free weight loss meal plan", n_results=3)
assert "gluten" in ctx.lower() or len(ctx) > 100
print(f"   ✅ Retrieval works ({len(ctx.split())} words returned)")

# 4. Streaming endpoint exists in app
print("\n4. Streaming SSE endpoint")
from app.generate import router
stream_routes = [r for r in router.routes if hasattr(r,'path') and 'stream' in r.path]
assert len(stream_routes) == 1, "Stream route not found"
print(f"   ✅ /api/generate/stream registered")

# 5. Full pipeline with mock Ollama response
print("\n5. Full pipeline simulation (mock response)")

MOCK_PLAN = {
    "summary": "A caloric deficit plan for sustainable weight loss at 0.5kg per week.",
    "meals": [
        {"time":"Breakfast","name":"Greek Yogurt Bowl","description":"Creamy yogurt with berries","calories":320,"macros":{"protein":28,"carbs":38,"fat":8}},
        {"time":"Lunch","name":"Chicken Salad","description":"Grilled chicken on greens","calories":480,"macros":{"protein":42,"carbs":20,"fat":22}},
        {"time":"Dinner","name":"Baked Salmon","description":"With roasted vegetables","calories":510,"macros":{"protein":38,"carbs":35,"fat":20}},
        {"time":"Snack","name":"Apple + Almonds","description":"Seasonal apple with almonds","calories":190,"macros":{"protein":4,"carbs":26,"fat":9}},
    ],
    "workouts": [
        {"day":"Day 1","focus":"Full Body Strength","exercises":[{"name":"Squats","sets":3,"reps":"15","rest":"60s"},{"name":"Push-ups","sets":3,"reps":"10","rest":"60s"}]},
        {"day":"Day 2","focus":"Cardio Zone 2","exercises":[{"name":"Brisk Walk","sets":1,"reps":"30 min","rest":"N/A"}]},
        {"day":"Day 3","focus":"Rest / Recovery","exercises":[]},
        {"day":"Day 4","focus":"Upper Body","exercises":[{"name":"Dumbbell Press","sets":3,"reps":"12","rest":"60s"}]},
    ],
    "tips": ["Track protein daily", "Sleep 8 hours for recovery", "Drink water before meals"],
    "dailyCalories": 1500,
    "hydration": "2.2L water daily"
}

plan = _parse_plan(json.dumps(MOCK_PLAN))
assert len(plan.meals)    == 4, f"Expected 4 meals, got {len(plan.meals)}"
assert len(plan.workouts) == 4, f"Expected 4 workout days"
assert len(plan.tips)     == 3
assert plan.daily_calories == 1500
print(f"   ✅ NutritionPlan validated: {len(plan.meals)} meals, {len(plan.workouts)} workout days")

# Verify macro structure
for meal in plan.meals:
    assert meal.macros.protein >= 0
    assert meal.calories > 0
print("   ✅ Macro values all valid")

# Verify rest day has no exercises
rest_days = [w for w in plan.workouts if w.focus == "Rest / Recovery"]
assert all(len(w.exercises) == 0 for w in rest_days)
print("   ✅ Rest days correctly have empty exercise lists")

# 6. Frontend build check
print("\n6. Frontend build")
dist = '/home/claude/nutrition-assistant/frontend/dist'
assert os.path.exists(f'{dist}/index.html'), "dist/index.html missing"
js_files = [f for f in os.listdir(f'{dist}/assets') if f.endswith('.js')]
assert js_files, "No JS bundle found"
import os.path
size = os.path.getsize(f'{dist}/assets/{js_files[0]}')
print(f"   ✅ Built: {js_files[0]} ({size//1024} KB)")

# 7. Component files exist
print("\n7. Frontend components")
components = [
    'src/components/ProfileForm.jsx',
    'src/components/StreamingIndicator.jsx',
    'src/components/MealCard.jsx',
    'src/components/WorkoutCard.jsx',
    'src/components/PlanView.jsx',
    'src/components/HistorySidebar.jsx',
    'src/hooks/useGenerate.js',
    'src/api/nutrition.js',
    'src/App.jsx',
]
base = '/home/claude/nutrition-assistant/frontend'
for f in components:
    path = f'{base}/{f}'
    assert os.path.exists(path), f"Missing: {f}"
    size = os.path.getsize(path)
    print(f"   ✅ {f} ({size} bytes)")

print("\n=== ALL PHASE 3 TESTS PASSED ✅ ===")
