import json
import joblib
from sklearn.metrics import classification_report, accuracy_score

# --- STEP 1: Load the saved Brain files ---
# This fixes the NameError
tfidf = joblib.load('tfidf_vectorizer.pkl')
model = joblib.load('intent_model.pkl')

# --- STEP 2: Load the Test Data ---
with open('data_small.json', 'r') as f:
    data = json.load(f)

test_queries = [item[0] for item in data['test']]
test_intents = [item[1] for item in data['test']]

# --- STEP 3: Generate Predictions ---
X_test = tfidf.transform(test_queries)
y_pred = model.predict(X_test)

# --- STEP 4: Calculate and Print Metrics ---
print("--- JARVIS MODEL PERFORMANCE REPORT ---")
print(f"Overall Accuracy: {accuracy_score(test_intents, y_pred) * 100:.2f}%")
print("\nDetailed Metrics (Precision, Recall, F1-Score):")
# We use zero_division=0 to handle cases where an intent wasn't found in test data
print(classification_report(test_intents, y_pred, zero_division=0))