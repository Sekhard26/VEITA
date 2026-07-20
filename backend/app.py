import os
import sys
import datetime
import threading
import joblib
import webbrowser
import urllib.parse
from dotenv import load_dotenv
import random
import pywhatkit
import pyautogui
import time

from camera_shutter import execute_voice_capture
from contacts import WHATSAPP_CONTACTS
from speech_engine import generate_and_play_audio
from google import genai 
from flask import Flask, request, jsonify
from flask_socketio import SocketIO, emit
from flask_cors import CORS

load_dotenv()

try:
    from send2trash import send2trash
    SEND2TRASH_AVAILABLE = True
except ImportError:
    SEND2TRASH_AVAILABLE = False

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
from config import SAFE_ZONE

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    print("[ERROR] GEMINI_API_KEY not found. Please check your .env file.")
    sys.exit(1)

client = genai.Client(api_key=api_key)

def ask_jarvis_llm(user_query):
    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=f"You are VEITA, a highly intelligent and concise AI assistant. Answer in 2-3 sentences max. User asks: {user_query}"
        )
        return response.text.replace("*", "").replace("#", "").strip()
    except Exception as e:
        print(f"[LLM ERROR] {e}")
        return "Sir, I am currently unable to access my global knowledge base."

try:
    tfidf = joblib.load(os.path.join(BASE_DIR, "tfidf_vectorizer.pkl"))
    model = joblib.load(os.path.join(BASE_DIR, "intent_model.pkl"))
    print("[OK] Local AI intent model loaded.")
except FileNotFoundError as e:
    print(f"[ERROR] Model file missing: {e}")
    sys.exit(1)

app = Flask(__name__)
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*")

def speak(text: str, status: str = 'speaking', emotion: str = 'neutral'):
    print(f"\n  VEITA ▶  {text}  [Emotion: {emotion}]")
    
    # 1. Emit the status to lock the frontend microphone
    socketio.emit('veita_status', {'status': status, 'text': text})
    
    # 2. WAIT 0.5s to ensure the WebSocket reaches React and the mic actually turns off
    time.sleep(0.5)
    
    # 3. NOW play the audio
    generate_and_play_audio(text, emotion)
    
    # 4. WAIT 0.5s after audio finishes to let any room echoes fade out
    time.sleep(0.5)
    
    if status not in ['shutting_down', 'thinking']: 
        socketio.emit('veita_status', {'status': 'idle'})

def extract_filename(text: str, default="veita_note.txt") -> str:
    words = text.split()
    
    # Strategy 1: Look for explicit markers like "called" or "named"
    for i, w in enumerate(words):
        if w in ("called", "named", "name") and i + 1 < len(words):
            name = words[i + 1]
            raw_name = name if "." in name else name + ".txt"
            return os.path.basename(raw_name)
            
    # Strategy 2: Directly look for any word that has a file extension (like .txt or .pdf)
    for w in words:
        if "." in w and len(w) > 2:
            return os.path.basename(w)
            
    # Strategy 3: Fallback if no specific name or extension was spoken
    return default
try:
    import pygetwindow as gw
    WINDOW_FOCUS_AVAILABLE = True
except ImportError:
    WINDOW_FOCUS_AVAILABLE = False

def force_window_to_front(window_title_keyword):
    if not WINDOW_FOCUS_AVAILABLE:
        return
    try:
        windows = gw.getAllWindows()
        for win in windows:
            if window_title_keyword.lower() in win.title.lower():
                if win.isMinimized:
                    win.restore()
                
                # --- WINDOWS 11 ERROR 0 BYPASS ---
                # Trick Windows into granting focus by simulating an Alt key press
                try:
                    win.activate()
                except Exception:
                    pyautogui.press('alt')
                    win.activate()
                return
    except Exception as e:
        print(f"  [FOCUS ERROR] Could not bring window to front: {e}")

def get_affirmation():
    affirmations = ["Right away, Sir.", "Opening that for you now.", "Got it, processing.", "Sure thing.", "On it, Sir."]
    return random.choice(affirmations)

def search_user_directories(target_filename: str) -> str:
    # 1. Search the SAFE_ZONE first (where the file was actually created)
    if os.path.exists(os.path.join(SAFE_ZONE, target_filename)):
        return os.path.join(SAFE_ZONE, target_filename)
        
    # 2. Fallback: Search general directories if not found in SAFE_ZONE
    user_home = os.path.expanduser("~")
    search_roots = [
        os.path.join(user_home, "OneDrive"),
        os.path.join(user_home, "Desktop"),
        os.path.join(user_home, "Documents")
    ]
    
    target_clean = target_filename.lower().replace(".txt", "").strip()
    
    for root_dir in search_roots:
        if not os.path.exists(root_dir): continue
        for root, dirs, files in os.walk(root_dir):
            for file in files:
                if target_clean in file.lower(): 
                    return os.path.join(root, file)
    return None

def handle(intent: str, text: str):
    if intent == "time":
        speak("The time is " + datetime.datetime.now().strftime("%I:%M %p"))
    elif intent == "date":
        speak("Today is " + datetime.datetime.now().strftime("%A, %B %d, %Y"))
    elif intent == "weather":
        speak(f"{get_affirmation()} Opening the weather forecast.")
        webbrowser.open("https://www.google.com/search?q=weather+today")
    elif intent == "news":
        speak(f"{get_affirmation()} Pulling up the latest news.")
        webbrowser.open("https://news.google.com")
    elif intent == "youtube":
        query = text.lower()
        for word in ["play", "on youtube", "youtube", "open", "search"]:
            query = query.replace(word, "").strip()
        if query:
            speak(f"{get_affirmation()} Playing {query} on YouTube.")
            pywhatkit.playonyt(query)
        else:
            speak(f"{get_affirmation()} Opening the YouTube home page.")
            webbrowser.open("https://www.youtube.com")
            
    elif intent in ("search", "google") or any(text.startswith(w) for w in ("search for ", "look up ", "search ", "google ")):
        query = text
        for trigger in ["search for ", "look up ", "search ", "google "]:
            if query.startswith(trigger):
                query = query[len(trigger):].strip()
                break
                
        if query:
            speak(f"Searching for {query}.")
            webbrowser.open("https://www.google.com/search?q=" + urllib.parse.quote(query))
        else:
            speak("What exactly would you like me to look up, Sir?", emotion='apologetic')

    elif intent in ("pause","play", "stop music", "pause music", "play music", "pause audio", "play again", "resume", "resume audio"):
        action_word = "Resuming" if any(w in text for w in ("play", "resume")) else "Interpreting"
        speak(f"{get_affirmation()} {action_word}")
        pyautogui.press('playpause')

    elif intent == "calculator":
        speak(f"{get_affirmation()} Launching calculator.")
        os.system("start calc" if os.name == "nt" else "gnome-calculator &")
        time.sleep(1.5)
        force_window_to_front("Calculator")
        
    elif intent == "notepad":
        speak(f"{get_affirmation()} Opening Notepad.")
        os.system("start notepad" if os.name == "nt" else "gedit &")
        time.sleep(1.5)
        force_window_to_front("Notepad")
        
    elif intent == "settings":
        speak(f"{get_affirmation()} Opening your system settings.")
        os.system("start ms-settings:" if os.name == "nt" else "gnome-control-center &")
        time.sleep(1.5)
        force_window_to_front("Settings")
    
    elif intent == "whatsapp":
        target_name = None
        for name in WHATSAPP_CONTACTS:
            if name.lower() in text.lower():
                target_name = name
                break
                
        if target_name:
            msg = "Hello from VEITA."
            if "saying" in text.lower():
                msg = text.lower().split("saying")[-1].strip()
                
            number = "+" + WHATSAPP_CONTACTS[target_name].replace("+", "")
            speak(f"{get_affirmation()} Preparing to message {target_name}. Please wait.", status='thinking')
            try:
                pywhatkit.sendwhatmsg_instantly(number, msg, wait_time=12, tab_close=True, close_time=3)
                speak("Message dispatched successfully.")
            except Exception as e:
                speak("I encountered an error communicating with the WhatsApp portal.", emotion='apologetic')
        else:
            speak(f"{get_affirmation()} Opening WhatsApp.")
            os.system("start whatsapp:" if os.name == "nt" else "open -a WhatsApp")

    elif intent == "camera":
        speak(f"{get_affirmation()} Starting the camera.")
        os.system("start microsoft.windows.camera:" if os.name == "nt" else "open -a Camera")
        time.sleep(2)
        force_window_to_front("Camera")

    elif intent == "create_file" or ("create" in text and any(w in text for w in ("file", "note", "document"))):
        fname = extract_filename(text)
        path  = os.path.join(SAFE_ZONE, fname)
        with open(path, "w") as f:
            f.write(f"Created by VEITA on {datetime.datetime.now()}\n\n")
        speak(f"Created the file {fname} in your workspace.")

    # Update the open_file block inside your handle() function:
    elif intent == "open_file" or ("open" in text and any(w in text for w in ("file", "document", "note"))):
        if ("that file" in text.lower() or text.lower() == "open that") and LAST_CREATED_FILE:
            target = LAST_CREATED_FILE
            speak(f"Opening the file we just created, {target}.")
        else:
            target = extract_filename(text, default="")
            
        if not target or target in [".txt", "file", "document", "note"]:
            speak("Which file should I open?")
            return
            
        found = search_user_directories(target)
        if found:
            speak(f"Opening {os.path.basename(found)}.")
            # Use os.startfile for Windows to trigger the default application
            os.startfile(found)
        else:
            speak(f"I couldn't locate {target} in your workspace or documents.")

    elif intent == "delete_file" or (any(w in text for w in ("delete", "remove")) and any(w in text for w in ("file", "note"))):
        # 1. Logic for "delete that file" shortcut
        if "that file" in text.lower() or text.lower() == "delete that":
            if LAST_CREATED_FILE:
                fname = LAST_CREATED_FILE
            else:
                speak("Which file should I delete, Sir?", emotion='apologetic')
                return
        else:
            fname = extract_filename(text)
            
        path  = os.path.join(SAFE_ZONE, fname)
        if os.path.exists(path):
            send2trash(path) if SEND2TRASH_AVAILABLE else os.remove(path)
            speak(f"{fname} has been safely removed.", emotion='serious')
            if fname == LAST_CREATED_FILE: LAST_CREATED_FILE = None # Clear memory
        else:
            speak(f"I couldn't locate {fname} to delete it, Sir.", emotion='apologetic')
            
    elif intent in ("greeting", "hello", "hi"):
        h = datetime.datetime.now().hour
        g = "Good morning" if h < 12 else ("Good afternoon" if h < 17 else "Good evening")
        speak(f"{g}, Sir. Systems are fully online and ready.", emotion='cheerful')

    elif intent == "list_files" or ("list" in text and any(w in text for w in ("files", "folder", "workspace"))):
        files = os.listdir(SAFE_ZONE)
        if files:
            speak(f"Your workspace currently holds {len(files)} file(s): {', '.join(files[:5])}.", emotion='neutral')
        else:
            speak("Your workspace appears to be empty right now.", emotion='apologetic')

    elif intent in ("goodbye", "bye"):
        speak("Goodbye, Sir. Powering down systems now.", status='shutting_down', emotion='serious')
    else:
        speak("Processing that command for you.", emotion='neutral')
        webbrowser.open("https://www.google.com/search?q=" + text.replace(" ", "+"))

def check_keywords(text: str):
    words = text.split()
    if any(w in ("hi", "hii", "hiii", "hello", "hey", "greetings") for w in words) or any(phrase in text for phrase in ("good morning", "good afternoon", "good evening", "what's up", "wassup")):
        return "greeting"
    if "youtube" in text: return "youtube"
    if "news" in text: return "news"
    if "weather" in text: return "weather"
    if "calculator" in text: return "calculator"
    if "notepad" in text: return "notepad"
    if "settings" in text: return "settings"
    if "whatsapp" in text: return "whatsapp"
    if "camera" in text: return "camera"
    if "time" in text: return "time"
    if "date" in text: return "date"
    if any(w in text for w in ("search for", "look up", "google")): return "search"
    if "create" in text and any(w in text for w in ("file", "note", "document")): return "create_file"
    if "open" in text and any(w in text for w in ("file", "document", "note")): return "open_file"
    if any(w in text for w in ("delete", "remove")) and any(w in text for w in ("file", "note")): return "delete_file"
    if "list" in text and any(w in text for w in ("files", "folder", "workspace")): return "list_files"
    return None

def process_command(command: str):
    if any(w in command for w in ("exit", "quit", "shut down", "stop veita")):
        speak("Sure sir, tell me when you need me.", status='shutting_down', emotion='serious')
        return

    try:
        clean_command = command.lower().strip()

        # ── PRIORITY 1: Hardware Bypass ──
        action_words = ["take", "click", "capture", "snap"]
        target_words = ["photo", "picture", "pic", "shot"]
        
        if any(a in clean_command for a in action_words) and any(t in clean_command for t in target_words):
            threading.Thread(target=execute_voice_capture, args=(speak,)).start()
            return
        
        media_triggers = ["pause", "stop music", "resume music", "mute", "stop playback", "pause audio", "pause music", "play again", "resume", "resume audio", "play music"]
        if any(trigger in clean_command for trigger in media_triggers):
            handle("pause", clean_command)
            return

        # ── PRIORITY 2: Keyword Intercept ──
        forced_intent = check_keywords(command)
        if forced_intent:
            handle(forced_intent, command)
            return

        # ── PRIORITY 3: Dynamic Web Extractor ──
        if clean_command.startswith("open "):
            target = clean_command.replace("open ", "").strip()
            if "." in target or " " not in target:
                url = target if "." in target else f"{target}.com"
                if not url.startswith("http"):
                    url = "https://" + url
                speak(f"{get_affirmation()} Opening {target}.", emotion='cheerful')
                webbrowser.open(url)
                return 

        if clean_command.startswith("search ") or clean_command.startswith("search for "):
            query = clean_command.replace("search for ", "").replace("search ", "").strip()
            if query:
                speak(f"Searching the web for {query}.", emotion='neutral')
                search_url = f"https://www.google.com/search?q={urllib.parse.quote(query)}"
                webbrowser.open(search_url)
                return 

        # ── PRIORITY 4: TF-IDF & Gemini Fallback ──
        clean_cmd = command
        for word in ["hey assistant", "hi assistant", "jarvis", "veita", "please", "can you", "could you"]:
            clean_cmd = clean_cmd.replace(word, "").strip()

        vec        = tfidf.transform([clean_cmd])
        intent     = model.predict(vec)[0]
        confidence = model.predict_proba(vec).max()

        print(f"  [AI]  intent='{intent}'  confidence={confidence:.0%} source=frontend")

        if intent == "oos" or confidence < 0.65:
            print("  [ROUTER] Routing to Gemini LLM...")
            speak("Let me think about that...", status='thinking', emotion='neutral') 
            smart_answer = ask_jarvis_llm(command)
            speak(smart_answer, emotion='neutral')
        else:
            handle(intent, command)

    except Exception as e:
        print(f"  [ERROR] {e}")
        speak("Something went wrong with the core processor. Please try again.", emotion='apologetic')

@socketio.on('connect')
def handle_connect():
    print("React Frontend connected!")
    emit('veita_status', {'status': 'idle'})

@socketio.on('user_command')
def handle_user_command(data):
    command = data.get('command', '').lower().strip()
    if command:
        print(f"  ⌨️   Command received from frontend: \"{command}\"")
        threading.Thread(target=process_command, args=(command,)).start()

if __name__ == "__main__":
    print("\n" + "=" * 55)
    print("   VEITA Hybrid Core Server Online (Localhost Only)")
    print("=" * 55)
    socketio.run(app, host='127.0.0.1', port=5000, debug=False, allow_unsafe_werkzeug=True)