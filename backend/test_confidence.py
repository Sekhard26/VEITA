import joblib

print("Loading model...")
try:
    tfidf = joblib.load('tfidf_vectorizer.pkl')
    model = joblib.load('intent_model.pkl')
    print("Model loaded successfully!\n")
except Exception as e:
    print(f"Error loading model: {e}")
    exit()

def test_confidence(command):
    # Apply the same cleaning rules used in app.py and train.py
    clean_cmd = command.lower().strip()
    for word in ["hey assistant", "hi assistant", "jarvis", "veita", "please", "can you", "could you"]:
        clean_cmd = clean_cmd.replace(word, "").strip()
        
    # Transform and predict
    vec = tfidf.transform([clean_cmd])
    intent = model.predict(vec)[0]
    confidence = model.predict_proba(vec).max()
    
    print(f"Original Input : '{command}'")
    print(f"Cleaned Input  : '{clean_cmd}'")
    print(f"Predicted Intent: {intent}")
    print(f"Confidence     : {confidence:.2%}")
    print("-" * 40)

if __name__ == "__main__":
    print("Type a command to test its confidence (or type 'exit' to quit):")
    while True:
        user_input = input(">> ")
        if user_input.lower() in ['exit', 'quit']:
            break
        test_confidence(user_input)
