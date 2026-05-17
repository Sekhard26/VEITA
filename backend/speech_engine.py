# speech_engine.py
import asyncio
import os
import time
import edge_tts
import pygame

from config import BASE_DIR

pygame.mixer.init()

TARGET_VOICE = "en-US-AriaNeural"  # Premium Cinematic Female Voice

def generate_and_play_audio(text: str, emotion: str = "neutral"):
    """
    Thread-safe acoustic execution pipeline with Dynamic Emotion Modulation.
    Adjusts pitch and playback rate instantly based on mapped intent states.
    """
    audio_path = os.path.join(BASE_DIR, "response.mp3")
    
    # ── Map Emotional States to Acoustic Parameters ──
    if emotion == "cheerful":
        rate_str, pitch_str = "+5%", "+5Hz"
    elif emotion == "excited":
        rate_str, pitch_str = "+12%", "+10Hz"
    elif emotion == "serious":
        rate_str, pitch_str = "-5%", "-6Hz"
    elif emotion == "apologetic":
        rate_str, pitch_str = "-10%", "-8Hz"
    else:  # default / neutral
        rate_str, pitch_str = "+0%", "+0Hz"
        
    try:
        # Clear hardware file locks securely
        if pygame.mixer.music.get_busy():
            pygame.mixer.music.stop()
            
        if hasattr(pygame.mixer.music, 'unload'):
            pygame.mixer.music.unload()
            
        time.sleep(0.1) 
        
        if os.path.exists(audio_path):
            try:
                os.remove(audio_path)
            except PermissionError:
                audio_path = os.path.join(BASE_DIR, f"response_{int(time.time())}.mp3")

        # ── Inject custom pitch and rate rules directly into Edge-TTS ──
        async def build_tts():
            communicate = edge_tts.Communicate(
                text, 
                TARGET_VOICE, 
                rate=rate_str, 
                pitch=pitch_str
            )
            await communicate.save(audio_path)
            
        asyncio.run(build_tts())
        
        pygame.mixer.music.load(audio_path)
        pygame.mixer.music.play()
        
        while pygame.mixer.music.get_busy():
            pygame.time.Clock().tick(10)
            
    except Exception as e:
        print(f"  [AUDIO ENGINE ERROR] Execution pipeline failure: {e}")
    finally:
        if hasattr(pygame.mixer.music, 'unload'):
            pygame.mixer.music.unload()