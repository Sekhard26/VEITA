# camera_shutter.py
import os
import time
import datetime
import cv2
import threading
import numpy as np

from config import SAFE_ZONE

# --- THE MUTEX LOCK ---
capture_lock = threading.Lock()

def execute_voice_capture(speak_callback):
    """Manages autonomous, thread-safe webcam access and image persistence."""
    
    if not capture_lock.acquire(blocking=False):
        print("  [CAMERA] Capture already in progress. Ignoring duplicate request.")
        return

    try:
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = os.path.join(SAFE_ZONE, f"veita_capture_{timestamp}.jpg")
        
        speak_callback("Accessing camera hardware...", status='thinking')
        
        # 1. FORCE DirectShow to stop the MSMF Thread Crash (-1072875772)
        cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        
        # 2. FORCE MJPG Codec and Resolution to stop the pixel artifacts
        cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'MJPG'))
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        if not cap.isOpened():
            speak_callback("I cannot access the camera. Another application might be using it.", emotion='apologetic')
            return

        # 3. SMART SENSOR WARM-UP
        # Wait until the camera actually returns LIGHT/PIXELS, not just a black buffer
        camera_ready = False
        for _ in range(30):  # Try for up to 3 seconds
            ret, frame = cap.read()
            if ret and frame is not None:
                # np.mean calculates the average brightness of the image.
                # A corrupted or pitch-black frame will have a score near 0.
                if np.mean(frame) > 5:  
                    camera_ready = True
                    break
            time.sleep(0.1)
            
        if not camera_ready:
            speak_callback("The camera sensor is returning a black screen. Please check your privacy shutter.", emotion='apologetic')
            cap.release()
            return

        # Voice-Driven Countdown
        speak_callback("Camera ready. Taking photo in 3...", status='idle')
        time.sleep(1)
        speak_callback("2...", status='idle')
        time.sleep(1)
        speak_callback("1...", status='idle')
        
        # Flush the buffer to ensure we capture the absolute present moment
        for _ in range(5):
            cap.read()
            
        ret, final_frame = cap.read()
        
        # Final safety check before saving
        if ret and final_frame is not None and np.mean(final_frame) > 5:
            final_output = cv2.flip(final_frame, 1)
            cv2.imwrite(output_path, final_output)
            speak_callback("Click! Photo successfully saved to your workspace.", emotion='excited')
        else:
            print("  [CAMERA ERROR] Frame returned Empty, Corrupted, or Black.")
            speak_callback("The camera failed to capture a valid frame.", emotion='apologetic')
            
        cap.release()
        
    finally:
        # Always release the lock!
        capture_lock.release()