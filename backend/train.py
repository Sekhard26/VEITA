import json
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
import joblib

# 1. Load Data
with open('data_small.json', 'r') as f:
    data = json.load(f)

# 2. Extract pairs for training
train_data = data['train']
queries = [item[0] for item in train_data]
intents = [item[1] for item in train_data]

# --- NEW STEP: Pre-clean training queries to match app.py input filtering ---
cleaned_queries = []
noise_words = ["hey assistant", "hi assistant", "jarvis", "veita", "please", "can you", "could you"]

for q in queries:
    clean_q = q.lower().strip()
    for word in noise_words:
        clean_q = clean_q.replace(word, "").strip()
    cleaned_queries.append(clean_q)

# 3. TF-IDF Vectorization (Optimized for Conversational AI)
tfidf = TfidfVectorizer(
    analyzer='word',        # Process whole words
    ngram_range=(1, 3),     # Capture 1-word, 2-word, and 3-word phrases
    sublinear_tf=True,      # Apply sublinear scaling to prevent repetitive words from dominating
    max_df=0.95,            # Ignore filler words that appear in 95% of all commands
    min_df=2                # Ignore bizarre typos that only exist once in the entire dataset
)
X = tfidf.fit_transform(cleaned_queries)

# 4. Train Logistic Regression Model (Balanced for Class Imbalance)
model = LogisticRegression(
    C=1.5,                      # Smoother regularization boundary
    class_weight='balanced',    # CRITICAL: Forces the model to treat all intents equally
    max_iter=1000               # Ensures math converges
)
model.fit(X, intents)

# 5. Save everything for your JARVIS script
joblib.dump(tfidf, 'tfidf_vectorizer.pkl')
joblib.dump(model, 'intent_model.pkl')

print("✅ Advanced TF-IDF Vectorizer saved as tfidf_vectorizer.pkl")
print("✅ Balanced Logistic Regression model saved as intent_model.pkl")