# camera_shutter.py
import os
import time
import datetime
import cv2

# 1. Pull configuration from the neutral config file, NOT app.py
from config import SAFE_ZONE

# 2. Accept the 'speak_callback' function as an argument
def execute_voice_capture(speak_callback):
    """Manages autonomous webcam access, visual countdown feeds, and image persistence."""
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = os.path.join(SAFE_ZONE, f"veita_capture_{timestamp}.jpg")
    
    # Force OpenCV to use the stable DirectShow backend
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    if not cap.isOpened():
        speak_callback("I am unable to access the camera hardware interface, Sir.")
        return

    time.sleep(1) # Stabilization delay
    
    # Inside camera_shutter.py trigger success line:
    speak_callback(f"Click! Photo successfully saved to your workspace.", status='idle', emotion='excited')
    
    countdown_duration = 5
    start_time = time.time()
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
                
            elapsed_time = time.time() - start_time
            remaining_time = int(countdown_duration - elapsed_time)
            
            preview_frame = cv2.flip(frame, 1)
            
            if remaining_time > 0:
                cv2.putText(
                    preview_frame, 
                    str(remaining_time), 
                    (preview_frame.shape[1]//2 - 50, preview_frame.shape[0]//2 + 50), 
                    cv2.FONT_HERSHEY_SIMPLEX, 
                    4, (0, 255, 255), 8, cv2.LINE_AA
                )
            
            cv2.imshow("VEITA Autonomous Shutter", preview_frame)
            cv2.waitKey(1)
            
            if remaining_time <= 0:
                ret_final, clean_frame = cap.read()
                if ret_final:
                    final_output = cv2.flip(clean_frame, 1)
                    cv2.imwrite(output_path, final_output)
                    speak_callback(f"Click! Photo successfully saved to your workspace.", status='idle')
                break
    except Exception as e:
        print(f"  [CAMERA AUTOMATION ERROR] {e}")
        speak_callback("An error occurred during frame encoding.")
    finally:
        cap.release()
        cv2.destroyAllWindows()