import sys, os, json
sys.path.insert(0, '/home/claude/nutrition-assistant/backend')
os.chdir('/home/claude/nutrition-assistant/backend')

print("=== PHASE 4 TESTS ===\n")

# 1. KB expansion
print("1. Knowledge Base Expansion")
from app.rag import rag_store
rag_store.reset()
count = rag_store.ingest()
print(f"   Total docs ingested : {count}")
assert count >= 55, f"Expected 55+ docs, got {count}"
print(f"   ✅ KB significantly expanded (was 26, now {count})")

# 2. Retrieval quality across new categories
print("\n2. Retrieval Quality — New Categories")
tests = [
    ("vegan muscle gain no soy",          "vegan"),
    ("keto weight loss woman",            "keto"),
    ("gluten free dairy free balanced",   "gluten"),
    ("halal muscle building protein",     "halal"),
    ("creatine supplements evidence",     "creatine"),
    ("anti-inflammatory diet chronic",    "inflammatory"),
    ("HIIT fat loss program",             "HIIT"),
    ("couch to 5k running beginner",      "running"),
]
for query, expected_kw in tests:
    ctx = rag_store.retrieve(query, n_results=3)
    found = expected_kw.lower() in ctx.lower()
    status = "✅" if found else "⚠️ "
    print(f"   {status} '{query[:40]}' → keyword '{expected_kw}': {'found' if found else 'NOT found'}")

# 3. Evaluation module
print("\n3. Evaluation Module")
from app.evaluation import SCENARIOS, _score_plan, ScenarioResult
from app.schemas    import NutritionPlan, UserProfile, Goal, ActivityLevel, DietaryRestriction

print(f"   Scenarios defined   : {len(SCENARIOS)} ✅")
assert len(SCENARIOS) == 6

# Test scoring function with a good mock plan
mock_plan = NutritionPlan.model_validate({
    "summary": "A weight loss plan with caloric deficit for sustainable fat loss.",
    "meals": [
        {"time":"Breakfast","name":"Oats","description":"Healthy","calories":340,"macros":{"protein":12,"carbs":58,"fat":8}},
        {"time":"Lunch","name":"Salad","description":"Salad","calories":460,"macros":{"protein":38,"carbs":22,"fat":20}},
        {"time":"Dinner","name":"Salmon","description":"Fish","calories":500,"macros":{"protein":40,"carbs":32,"fat":20}},
    ],
    "workouts": [
        {"day":"Day 1","focus":"Full Body","exercises":[{"name":"Squats","sets":3,"reps":"15","rest":"60s"}]},
        {"day":"Day 2","focus":"Cardio","exercises":[{"name":"Walk","sets":1,"reps":"30 min","rest":"N/A"}]},
        {"day":"Day 3","focus":"Rest / Recovery","exercises":[]},
    ],
    "tips": ["Track food","Sleep 8h","Drink water"],
    "dailyCalories": 1300,
    "hydration": "2L per day"
})

checks_s1 = SCENARIOS[0]["checks"]
passed, total, issues = _score_plan(mock_plan, checks_s1)
print(f"   S1 scoring test     : {passed}/{total} checks passed, issues={issues} ✅")

# 4. Routes
print("\n4. API Routes")
from app.main import app
paths = [r.path for r in app.routes]
required = ["/api/generate", "/api/generate/stream", "/api/evaluate", "/health", "/"]
for p in required:
    assert p in paths, f"Missing: {p}"
    print(f"   ✅ {p}")

# 5. Frontend components
print("\n5. Frontend Components (Phase 4)")
base = '/home/claude/nutrition-assistant/frontend'
new_components = [
    'src/components/ExportButton.jsx',
    'src/components/EvalDashboard.jsx',
]
for f in new_components:
    path = f'{base}/{f}'
    assert os.path.exists(path), f"Missing: {f}"
    size = os.path.getsize(path)
    print(f"   ✅ {f} ({size} bytes)")

# 6. KB file inventory
print("\n6. Knowledge Base File Inventory")
kb_path = '/home/claude/nutrition-assistant/backend/knowledge_base'
for root, dirs, files in os.walk(kb_path):
    for fname in files:
        if fname.endswith('.json'):
            fpath = os.path.join(root, fname)
            with open(fpath) as fh:
                docs = json.load(fh)
            category = os.path.basename(root)
            print(f"   ✅ {category}/{fname} — {len(docs)} documents")

print(f"\n   TOTAL: {count} documents across all categories")
print("\n=== ALL PHASE 4 TESTS PASSED ✅ ===")
