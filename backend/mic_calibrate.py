"""
VEITA - Microphone Calibration & Diagnostic Tool
=================================================
Run this BEFORE running jarvis.py to:
  1. Check if your microphone is working
  2. Find the right energy_threshold for YOUR environment
  3. Test noise reduction
  4. Verify Google Speech API connection

Usage:
    python mic_calibrate.py
"""

import speech_recognition as sr
import numpy as np
import time

try:
    import noisereduce as nr
    NR_OK = True
except ImportError:
    NR_OK = False

def print_banner(text):
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60)

def check_microphones():
    print_banner("STEP 1: Available Microphones")
    mics = sr.Microphone.list_microphone_names()
    if not mics:
        print("[ERROR] No microphone found! Connect a mic and retry.")
        return False
    for i, mic in enumerate(mics):
        print(f"  [{i}] {mic}")
    print(f"\n  Default mic index: {sr.Microphone().device_index}")
    return True

def measure_noise_level():
    print_banner("STEP 2: Background Noise Level Measurement")
    print("  Stay QUIET for 3 seconds — measuring ambient noise...")

    r = sr.Recognizer()
    r.dynamic_energy_threshold = False  # Fixed threshold for measurement

    levels = []
    with sr.Microphone(sample_rate=16000) as source:
        for _ in range(6):
            audio = r.record(source, duration=0.5)
            raw = np.frombuffer(audio.get_raw_data(), dtype=np.int16).astype(np.float32)
            rms = np.sqrt(np.mean(raw**2))
            levels.append(rms)
            print(f"  Sample RMS level: {rms:.0f}")
            time.sleep(0.1)

    avg_noise = np.mean(levels)
    recommended_threshold = avg_noise * 2.5  # 2.5x noise floor

    print(f"\n  Average noise RMS : {avg_noise:.0f}")
    print(f"  Recommended ENERGY_THRESHOLD in jarvis.py : {recommended_threshold:.0f}")
    print("\n  GUIDE:")
    print("    < 200  → Very quiet room   (lower threshold = more sensitive)")
    print("    200-500 → Normal office/home")
    print("    500-1000 → Noisy environment")
    print("    > 1000  → Very noisy (canteen, street) — use noise reduction")
    return recommended_threshold

def test_recognition(threshold):
    print_banner("STEP 3: Voice Recognition Test")
    print("  Say something clearly after 'Listening...'")
    print("  (Will try 3 times)\n")

    r = sr.Recognizer()
    r.energy_threshold         = threshold
    r.dynamic_energy_threshold = True
    r.pause_threshold          = 0.8

    for attempt in range(1, 4):
        print(f"  Attempt {attempt}/3:")
        try:
            with sr.Microphone(sample_rate=16000) as source:
                r.adjust_for_ambient_noise(source, duration=1.5)
                print("  Listening... speak now!")
                audio = r.listen(source, timeout=5, phrase_time_limit=8)

            if NR_OK:
                print("  Applying noise reduction...")
                raw = np.frombuffer(audio.get_raw_data(), dtype=np.int16).astype(np.float32)
                cleaned = nr.reduce_noise(y=raw, sr=audio.sample_rate,
                                          stationary=False, prop_decrease=0.8)
                audio = sr.AudioData(cleaned.astype(np.int16).tobytes(),
                                     audio.sample_rate, audio.sample_width)

            text = r.recognize_google(audio, language="en-IN").lower()
            print(f"  [SUCCESS] Recognised: '{text}'")
            return True

        except sr.WaitTimeoutError:
            print("  [TIMEOUT] No speech detected")
        except sr.UnknownValueError:
            print("  [UNCLEAR] Speech detected but not understood")
        except sr.RequestError as e:
            print(f"  [NETWORK ERROR] {e}")
            print("  Check your internet connection!")
            return False

    print("  [FAIL] Recognition failed 3 times.")
    print("  Tips: Speak louder, move closer to mic, reduce background noise")
    return False

def check_noise_reduction():
    print_banner("STEP 4: Noise Reduction Status")
    if NR_OK:
        print("  [OK] noisereduce is installed and ready.")
        print("       Noisy environment support: ACTIVE")
    else:
        print("  [MISSING] noisereduce is NOT installed.")
        print("  Install it: pip install noisereduce")
        print("  Without it, VEITA will struggle in noisy environments.")

def print_summary(threshold):
    print_banner("CALIBRATION COMPLETE — Action Required")
    print(f"\n  Open jarvis.py and set this line:")
    print(f"\n      ENERGY_THRESHOLD = {threshold:.0f}")
    print(f"\n  (Current default is 250 — adjust if tests failed)")
    print("\n  Also make sure these are set in jarvis.py:")
    print("      DYNAMIC_ENERGY         = True")
    print("      AMBIENT_NOISE_DURATION = 2.0")
    print("      NOISE_PROP_DECREASE    = 0.80")
    print("\n  You are ready to run: python jarvis.py")

if __name__ == "__main__":
    print_banner("VEITA Microphone Calibration Tool")
    ok = check_microphones()
    if ok:
        threshold = measure_noise_level()
        test_recognition(threshold)
        check_noise_reduction()
        print_summary(threshold)
        