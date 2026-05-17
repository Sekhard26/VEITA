import google.generativeai as genai
import os
from dotenv import load_dotenv

# Load your key from the .env file
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("No API key found in .env file!")
else:
    genai.configure(api_key=api_key)
    print("Your allowed models are:")
    try:
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                print(f" -> {m.name}")
    except Exception as e:
        print(f"API Error: {e}")