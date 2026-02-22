from security.narrative_security_guard import (
    NarrativeSecurityGuard,
    NarrativeWindow
)


from ml.train_model import train_model
from features.narrative_features import build_features

# -------------------------
# Step 1: Aggregate windows
# -------------------------
windows = build_features("data/reuters_news.xlsx")

# -------------------------
# Step 2: SECURITY GATE
# -------------------------
security_result = NarrativeSecurityGuard.cross_check(windows)

if security_result.status != "VERIFIED":
    print("🚨 Narrative blocked:", security_result.reasons)
    exit(0)

print("✅ Narrative verified — proceeding to ML")

# -------------------------
# Step 3: ML TRAINING
# -------------------------
from ml.dataset_builder import build_training_matrix
X, y = build_training_matrix(windows)
model = train_model(X, y)
