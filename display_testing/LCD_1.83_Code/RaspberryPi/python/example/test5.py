#!/usr/bin/python
# -*- coding: UTF-8 -*-
import sys
import time
import os
import cv2
import RPi.GPIO as GPIO
import numpy as np # Need NumPy for the filter math
from PIL import Image, ImageDraw, ImageFont
from threading import Thread

# Add library path
sys.path.append("..")
from lib import LCD_1inch83

# --- CONFIGURATION ---
BUTTON_PIN = 5
SAVE_FILENAME = "capture_retro.jpg"
TARGET_WIDTH = 280
TARGET_HEIGHT = 240

# UI Colors
COLOR_RED = (255, 50, 50)
COLOR_WHITE = (255, 255, 230) # Slightly yellowish white for retro look
COLOR_GREY = (100, 100, 80)

# ==========================================
# --- RETRO FILTER SETUP ---
# ==========================================

# 1. Define the Sepia Color Matrix
# This specific combination of numbers converts BGR to a Sepia tone.
SEPIA_MATRIX = np.array([[0.272, 0.534, 0.131],
                         [0.349, 0.686, 0.168],
                         [0.393, 0.769, 0.189]])

# 2. Generate the Vignette Mask (Pre-calculated for speed)
# We create this ONCE at startup, not every frame.
print("Generating vignette mask...")
# Create coordinate grids
X_grid, Y_grid = np.meshgrid(np.linspace(-1, 1, TARGET_WIDTH), np.linspace(-1, 1, TARGET_HEIGHT))
# Calculate distance from center
dist_from_center = np.sqrt(X_grid**2 + Y_grid**2)
# Create radial gradient (1 in center, 0 at edges)
vignette_mask = 1 - np.clip(dist_from_center, 0, 1)
# Make it darker at edges (adjust the '1.5' to change strength)
vignette_mask = vignette_mask ** 1.5
# Expand to 3 channels (for BGR image multiplication)
vignette_mask_3ch = np.dstack((vignette_mask, vignette_mask, vignette_mask))

# ==========================================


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

# --- UI DRAWING FUNCTION (Slightly tweaked for retro look) ---
def draw_camera_interface(draw_obj, width, height):
    # Blinking REC Dot
    if int(time.time() * 2) % 2 == 0:
        draw_obj.ellipse((10, 10, 25, 25), fill=COLOR_RED)
    
    # Retro Date Stamp Style text
    draw_obj.text((32, 8), "REC 1985", fill=COLOR_WHITE, font=font_ui)

    # Minimal Crosshair
    mid_x, mid_y = width // 2, height // 2
    draw_obj.rectangle((mid_x-2, mid_y-2, mid_x+2, mid_y+2), outline=COLOR_GREY)

# --- MAIN PROGRAM ---
try:
    print("Initializing Display...")
    disp = LCD_1inch83.LCD_1inch83()
    disp.Init()
    disp.clear()
    disp.bl_DutyCycle(100)

    try:
        # Using default font for that blocky VCR look, increase size if needed
        font_ui = ImageFont.load_default()
    except: pass

    print(f"Initializing Button on GPIO {BUTTON_PIN}...")
    GPIO.setmode(GPIO.BCM)
    GPIO.setup(BUTTON_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)

    print("Starting Retro Camera...")
    camera = FastCamera().start()

    while True:
        # 1. Get Frame
        frame = camera.read()
        
        if frame is not None:
            # 2a. Resize first (important for vignette mask to match)
            frame_resized = cv2.resize(frame, (TARGET_WIDTH, TARGET_HEIGHT), interpolation=cv2.INTER_NEAREST)

            # =========================================
            # 2b. APPLY RETRO FILTERS (The Magic Step)
            # =========================================
            
            # Apply Sepia Matrix (Fast math operation)
            retro_frame = cv2.transform(frame_resized, SEPIA_MATRIX)
            
            # Apply Vignette Mask (Multiply image by the dark corners mask)
            # We convert to float for multiplication, then back to uint8 for display
            retro_frame = (retro_frame.astype(float) * vignette_mask_3ch).astype(np.uint8)
            
            # Optional: Add a little noise/grain for texture (Costs some speed)
            # noise = np.random.randint(0, 30, (TARGET_HEIGHT, TARGET_WIDTH, 3), dtype='uint8')
            # retro_frame = cv2.add(retro_frame, noise)
            # =========================================

            # 3. Convert to PIL for UI drawing
            # Note: retro_frame is still BGR, convert to RGB for PIL
            frame_rgb = cv2.cvtColor(retro_frame, cv2.COLOR_BGR2RGB)
            pil_image = Image.fromarray(frame_rgb)

            # 4. Draw UI Overlay
            draw = ImageDraw.Draw(pil_image)
            draw_camera_interface(draw, TARGET_WIDTH, TARGET_HEIGHT)

            # 5. Rotate and Show
            disp_image = pil_image.rotate(90, expand=True)
            disp.ShowImage(disp_image)

            # 6. Check Button
            if GPIO.input(BUTTON_PIN) == 0:
                print("\n📸 SNAP (Retro)!")
                # Convert PIL image (which has filter + UI) back to BGR to save
                save_img_bgr = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)
                cv2.imwrite(SAVE_FILENAME, save_img_bgr)
                time.sleep(2)
                if os.path.exists(SAVE_FILENAME): os.remove(SAVE_FILENAME)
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
    camera.stop()
    disp.module_exit()
    GPIO.cleanup()
    exit()
