#!/usr/bin/python
# -*- coding: UTF-8 -*-
import sys
import time
import os
import cv2
import RPi.GPIO as GPIO
from PIL import Image
from threading import Thread

# Add library path
sys.path.append("..")
from lib import LCD_1inch83

# --- CONFIGURATION ---
BUTTON_PIN = 5
SAVE_FILENAME = "capture_fast.jpg"
TARGET_WIDTH = 280
TARGET_HEIGHT = 240

# --- THE SPEED FIX: THREADED CAMERA CLASS ---
class FastCamera:
    def __init__(self):
        # Initialize the camera
        self.stream = cv2.VideoCapture(0)
        # Force low resolution for speed
        self.stream.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
        self.stream.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
        # Minimize the buffer so we don't look at old frames
        self.stream.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        
        # Read the first frame
        (self.grabbed, self.frame) = self.stream.read()
        self.stopped = False

    def start(self):
        # Start the background thread
        Thread(target=self.update, args=()).start()
        return self

    def update(self):
        # This keeps looping infinitely, grabbing the LATEST frame
        # so the buffer never fills up with old junk.
        while not self.stopped:
            if not self.grabbed:
                self.stop()
            else:
                (self.grabbed, self.frame) = self.stream.read()

    def read(self):
        # Return the most recent frame
        return self.frame

    def stop(self):
        self.stopped = True
        self.stream.release()

# --- MAIN PROGRAM ---
try:
    print("Initializing Display...")
    disp = LCD_1inch83.LCD_1inch83()
    disp.Init()
    disp.clear()
    disp.bl_DutyCycle(100)

    print(f"Initializing Button on GPIO {BUTTON_PIN}...")
    GPIO.setmode(GPIO.BCM)
    GPIO.setup(BUTTON_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)

    print("Initializing Fast Camera...")
    # We use our custom class instead of standard cv2.VideoCapture
    camera = FastCamera().start()

    print("--- TURBO MODE READY ---")

    while True:
        # 1. Grab the freshest frame from our thread
        frame = camera.read()
        
        if frame is not None:
            # 2. OPTIMIZATION: Resize using OpenCV (Faster than PIL)
            # We resize to 280x240 immediately
            # INTER_NEAREST is the fastest resizing method (slightly pixelated but fast)
            frame_resized = cv2.resize(frame, (TARGET_WIDTH, TARGET_HEIGHT), interpolation=cv2.INTER_NEAREST)

            # 3. Convert to RGB for screen
            frame_rgb = cv2.cvtColor(frame_resized, cv2.COLOR_BGR2RGB)
            pil_image = Image.fromarray(frame_rgb)

            # 4. Rotate for the screen
            disp_image = pil_image.rotate(90, expand=True)
            
            # 5. Show it
            disp.ShowImage(disp_image)

            # 6. Check Button
            if GPIO.input(BUTTON_PIN) == 0:
                print("\n📸 SNAP!")
                
                # Save the raw frame (better quality)
                cv2.imwrite(SAVE_FILENAME, frame)
                
                # Freeze screen for 2 seconds (Reduced from 3 for speed)
                time.sleep(2)
                
                if os.path.exists(SAVE_FILENAME):
                    os.remove(SAVE_FILENAME)
                
                print("   Resuming...")
                while GPIO.input(BUTTON_PIN) == 0:
                    time.sleep(0.1)
        else:
            time.sleep(0.1)

except KeyboardInterrupt:
    print("\nStopping...")
    camera.stop()
    disp.module_exit()
    GPIO.cleanup()
    exit()

except Exception as e:
    print(f"Error: {e}")
    camera.stop()
    disp.module_exit()
    GPIO.cleanup()
    exit()
