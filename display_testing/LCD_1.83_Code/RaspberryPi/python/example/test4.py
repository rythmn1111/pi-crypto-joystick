#!/usr/bin/python
# -*- coding: UTF-8 -*-
import sys
import time
import os
import cv2
import RPi.GPIO as GPIO
from PIL import Image, ImageDraw, ImageFont
from threading import Thread

# Add library path
sys.path.append("..")
from lib import LCD_1inch83

# --- CONFIGURATION ---
BUTTON_PIN = 5
SAVE_FILENAME = "capture_ui.jpg"
TARGET_WIDTH = 280  # Landscape width
TARGET_HEIGHT = 240 # Landscape height

# UI Colors (RGB tuples)
COLOR_RED = (255, 50, 50)
COLOR_WHITE = (255, 255, 255)
COLOR_GREEN = (50, 255, 50)
COLOR_GREY = (100, 100, 100)

# --- FAST CAMERA THREAD (Same as before) ---
class FastCamera:
    def __init__(self):
        self.stream = cv2.VideoCapture(0)
        self.stream.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
        self.stream.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
        self.stream.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        (self.grabbed, self.frame) = self.stream.read()
        self.stopped = False

    def start(self):
        Thread(target=self.update, args=()).start()
        return self

    def update(self):
        while not self.stopped:
            if not self.grabbed:
                self.stop()
            else:
                (self.grabbed, self.frame) = self.stream.read()

    def read(self):
        return self.frame

    def stop(self):
        self.stopped = True
        self.stream.release()

# --- THE NEW UI DRAWING FUNCTION ---
def draw_camera_interface(draw_obj, width, height):
    """Draws UI elements on top of the PIL image frame."""
    
    # 1. Blinking REC Dot (Top Left)
    # Uses current time to toggle visibility every half second
    if int(time.time() * 2) % 2 == 0:
        # Draw filled red circle
        draw_obj.ellipse((10, 10, 25, 25), fill=COLOR_RED, outline=COLOR_RED)
    
    draw_obj.text((32, 8), "REC", fill=COLOR_WHITE, font=font_ui)

    # 2. Center Crosshair ( Subtle lines )
    mid_x = width // 2
    mid_y = height // 2
    # Horizontal line
    draw_obj.line((mid_x - 15, mid_y, mid_x + 15, mid_y), fill=COLOR_GREY, width=1)
    # Vertical line
    draw_obj.line((mid_x, mid_y - 15, mid_x, mid_y + 15), fill=COLOR_GREY, width=1)

    # 3. Fake Battery Indicator (Top Right)
    bat_x = width - 40
    bat_y = 10
    # Battery Outline
    draw_obj.rectangle((bat_x, bat_y, bat_x + 25, bat_y + 12), outline=COLOR_WHITE, width=2)
    # Battery Terminal bump
    draw_obj.rectangle((bat_x + 25, bat_y + 3, bat_x + 27, bat_y + 9), fill=COLOR_WHITE)
    # Battery Fill (Simulate 75% full)
    draw_obj.rectangle((bat_x + 2, bat_y + 2, bat_x + 18, bat_y + 10), fill=COLOR_GREEN)


# --- MAIN PROGRAM ---
try:
    print("Initializing Display...")
    disp = LCD_1inch83.LCD_1inch83()
    disp.Init()
    disp.clear()
    disp.bl_DutyCycle(100)

    # Load Fonts (Adjust path if your fonts are somewhere else)
    try:
        font_ui = ImageFont.truetype("../Font/Font01.ttf", 18)
    except IOError:
        print("⚠️ Warning: Font file not found. Using ugly default font.")
        font_ui = ImageFont.load_default()

    print(f"Initializing Button on GPIO {BUTTON_PIN}...")
    GPIO.setmode(GPIO.BCM)
    GPIO.setup(BUTTON_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)

    print("Starting Fast Camera with UI...")
    camera = FastCamera().start()

    while True:
        # 1. Get Frame
        frame = camera.read()
        
        if frame is not None:
            # 2. Resize (OpenCV is fast)
            frame_resized = cv2.resize(frame, (TARGET_WIDTH, TARGET_HEIGHT), interpolation=cv2.INTER_NEAREST)

            # 3. Convert to PIL (Required for drawing nice UI)
            frame_rgb = cv2.cvtColor(frame_resized, cv2.COLOR_BGR2RGB)
            pil_image = Image.fromarray(frame_rgb)

            # =========================================
            # 4. DRAW THE UI OVERLAY HERE
            # =========================================
            # Create a drawing object on top of the image
            draw = ImageDraw.Draw(pil_image)
            # Call our helper function to draw shapes/text
            draw_camera_interface(draw, TARGET_WIDTH, TARGET_HEIGHT)
            # =========================================

            # 5. Rotate for screen orientation
            disp_image = pil_image.rotate(90, expand=True)
            
            # 6. Show it
            disp.ShowImage(disp_image)

            # 7. Check Button
            if GPIO.input(BUTTON_PIN) == 0:
                print("\n📸 SNAP with UI!")
                # Save the image exactly as it looks on screen (with UI)
                # We must convert PIL back to OpenCV BGR format to save
                save_img_bgr = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)
                cv2.imwrite(SAVE_FILENAME, save_img_bgr)
                
                time.sleep(2)
                if os.path.exists(SAVE_FILENAME):
                    os.remove(SAVE_FILENAME)
                print("   Resuming...")
                while GPIO.input(BUTTON_PIN) == 0: time.sleep(0.1)
        else:
            time.sleep(0.05)

except KeyboardInterrupt:
    print("\nStopping...")
    camera.stop()
    disp.module_exit()
    GPIO.cleanup()
    exit()
except Exception as e:
    print(f"Error: {e}")
    # Need numpy for the save conversion if it fails earlier
    import numpy as np 
    camera.stop()
    disp.module_exit()
    GPIO.cleanup()
    exit()
