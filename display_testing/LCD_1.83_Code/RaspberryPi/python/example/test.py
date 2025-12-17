#!/usr/bin/python
# -*- coding: UTF-8 -*-
import sys
import time
import os
import cv2
import RPi.GPIO as GPIO  # Use the standard library instead of gpiozero
from PIL import Image

# Add library path
sys.path.append("..")
from lib import LCD_1inch83

# --- CONFIGURATION ---
BUTTON_PIN = 5
SAVE_FILENAME = "capture.jpg"

try:
    # 1. Initialize Display
    print("Initializing Display...")
    disp = LCD_1inch83.LCD_1inch83()
    disp.Init()
    disp.clear()
    disp.bl_DutyCycle(100)

    # 2. Initialize Button (Using RPi.GPIO Polling to prevent crashes)
    print(f"Initializing Button on GPIO {BUTTON_PIN}...")
    GPIO.setmode(GPIO.BCM)
    # Set button as Input with internal Pull-Up Resistor
    GPIO.setup(BUTTON_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)

    # 3. Initialize Camera
    print("Initializing Camera...")
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)

    if not cap.isOpened():
        print("❌ Error: Camera not found.")
        sys.exit()

    print("--- READY ---")
    print("Press the button to snap!")

    while True:
        # 4. Live View Loop
        ret, frame = cap.read()
        
        if ret:
            # Convert for Screen
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            pil_image = Image.fromarray(frame_rgb)
            disp_image = pil_image.resize((240, 280))
            disp.ShowImage(disp_image)

            # 5. CHECK BUTTON (POLLING)
            # We check if the button is LOW (0). 
            # It reads 0 when pressed because it connects to Ground.
            if GPIO.input(BUTTON_PIN) == 0:
                print("\n📸 SNAP! Taking picture...")
                
                # Save
                cv2.imwrite(SAVE_FILENAME, frame)
                print(f"   Saved {SAVE_FILENAME}")
                
                # Freeze screen for 3 seconds
                time.sleep(3)
                
                # Delete
                if os.path.exists(SAVE_FILENAME):
                    os.remove(SAVE_FILENAME)
                    print("   Deleted temp file.")
                
                print("   Resuming Live View...")
                # Wait for button release so we don't take 10 photos at once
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
