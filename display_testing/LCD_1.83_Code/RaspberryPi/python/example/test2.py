#!/usr/bin/python
# -*- coding: UTF-8 -*-
import sys
import time
import os
import cv2
import RPi.GPIO as GPIO
from PIL import Image

# Add library path
sys.path.append("..")
from lib import LCD_1inch83

# --- CONFIGURATION ---
BUTTON_PIN = 5
SAVE_FILENAME = "capture_landscape.jpg"

# SCREEN SETTINGS
# The physical screen is 240(W) x 280(H) pixels.
# Since we are rotating it, our "Target" logic is swapped.
TARGET_WIDTH = 280  
TARGET_HEIGHT = 240

try:
    # 1. Initialize Display
    print("Initializing Display...")
    disp = LCD_1inch83.LCD_1inch83()
    disp.Init()
    disp.clear()
    disp.bl_DutyCycle(100)

    # 2. Initialize Button (Polling Mode)
    print(f"Initializing Button on GPIO {BUTTON_PIN}...")
    GPIO.setmode(GPIO.BCM)
    GPIO.setup(BUTTON_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)

    # 3. Initialize Camera
    print("Initializing Camera...")
    cap = cv2.VideoCapture(0)
    # We ask for a standard 4:3 landscape resolution
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)

    if not cap.isOpened():
        print("❌ Error: Camera not found.")
        sys.exit()

    print("--- READY (LANDSCAPE MODE) ---")
    print("Hold the screen sideways!")

    while True:
        # 4. Live View Loop
        ret, frame = cap.read()
        
        if ret:
            # Convert BGR -> RGB
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            pil_image = Image.fromarray(frame_rgb)
            
            # --- THE LANDSCAPE TRICK ---
            # 1. Resize to 280x240 (Wider shape)
            pil_image = pil_image.resize((TARGET_WIDTH, TARGET_HEIGHT))
            
            # 2. Rotate 90 degrees to fit the physical vertical screen
            # (Use 270 if it's upside down for how you are holding it)
            disp_image = pil_image.rotate(90, expand=True)
            
            # Show Image
            disp.ShowImage(disp_image)

            # 5. Check Button
            if GPIO.input(BUTTON_PIN) == 0:
                print("\n📸 SNAP! Saving Landscape Image...")
                
                # We save the ROTATED image so it looks correct on your computer too
                # Convert back to BGR for OpenCV saving
                # (Or you can just save 'frame' if you want the raw camera file)
                save_img = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
                cv2.imwrite(SAVE_FILENAME, save_img)
                print(f"   Saved {SAVE_FILENAME}")
                
                # Freeze screen
                time.sleep(3)
                
                # Delete
                if os.path.exists(SAVE_FILENAME):
                    os.remove(SAVE_FILENAME)
                    print("   Deleted temp file.")
                
                print("   Resuming...")
                while GPIO.input(BUTTON_PIN) == 0:
                    time.sleep(0.1)

        else:
            print("Failed to grab frame.")
            break

except KeyboardInterrupt:
    print("\nStopping...")
    cap.release()
    disp.module_exit()
    GPIO.cleanup()
    exit()

except Exception as e:
    print(f"Error: {e}")
    cap.release()
    disp.module_exit()
    GPIO.cleanup()
    exit()
