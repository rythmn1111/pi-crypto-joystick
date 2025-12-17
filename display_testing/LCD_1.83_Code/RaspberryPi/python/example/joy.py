import os
import sys
import time
import board
import busio
from PIL import Image, ImageDraw, ImageFont

# --- IMPORTS FROM YOUR REFERENCE CODE ---
sys.path.append("..") # Must be in the 'examples' folder for this to work!
from lib import LCD_1inch83

# --- IMPORTS FOR JOYSTICK ---
from adafruit_ads1x15.ads1115 import ADS1115
from adafruit_ads1x15.analog_in import AnalogIn

# =========================================
# 1. SETUP THE SCREEN
# =========================================
print("Initializing Screen...")
# Raspberry Pi pin configuration (From your code):
RST = 27
DC = 25
BL = 18

try:
    disp = LCD_1inch83.LCD_1inch83()
    disp.Init()
    disp.clear()
    disp.bl_DutyCycle(100) # Full Brightness
except Exception as e:
    print(f"Screen Error: {e}")
    sys.exit()

# =========================================
# 2. SETUP THE JOYSTICK
# =========================================
print("Initializing Joystick...")
try:
    # Create the I2C bus
    i2c = busio.I2C(board.SCL, board.SDA)
    # Create the ADC object using the ADS1115
    ads = ADS1115(i2c)
    # Create single-ended input on Channel 0 and 1
    # Using 0 and 1 directly to avoid "AttributeError"
    chan_x = AnalogIn(ads, 0) # VRX
    chan_y = AnalogIn(ads, 1) # VRY
except Exception as e:
    print(f"Joystick Error: {e}")
    sys.exit()

# =========================================
# 3. GAME VARIABLES
# =========================================
# Screen dimensions
WIDTH = disp.width   # 240
HEIGHT = disp.height # 280

# Player (The Red Dot) starting position
player_x = WIDTH // 2
player_y = HEIGHT // 2
player_size = 10
speed = 10  # How fast the dot moves

# Joystick "Deadzone" 
# Center is usually ~13000. 
# We only move if value is < 8000 or > 18000
LOW_THRESHOLD = 8000
HIGH_THRESHOLD = 18000

print("Starting Game Loop! Press Ctrl+C to exit.")

try:
    while True:
        # --- A. READ JOYSTICK ---
        x_val = chan_x.value
        y_val = chan_y.value
        
        # --- B. UPDATE POSITION (Logic) ---
        # Note: Directions might need swapping depending on how you mounted the stick
        
        # Move Left/Right
        if x_val < LOW_THRESHOLD:
            player_x -= speed # Move Left
        elif x_val > HIGH_THRESHOLD:
            player_x += speed # Move Right
            
        # Move Up/Down
        if y_val < LOW_THRESHOLD:
            player_y -= speed # Move Up
        elif y_val > HIGH_THRESHOLD:
            player_y += speed # Move Down

        # --- C. KEEP PLAYER ON SCREEN (Boundary Check) ---
        if player_x < 0: player_x = 0
        if player_x > WIDTH - player_size: player_x = WIDTH - player_size
        if player_y < 0: player_y = 0
        if player_y > HEIGHT - player_size: player_y = HEIGHT - player_size

        # --- D. DRAW EVERYTHING ---
        # 1. Create a blank new image (Clears the previous frame)
        image = Image.new("RGB", (WIDTH, HEIGHT), "BLACK")
        draw = ImageDraw.Draw(image)

        # 2. Draw the Player
        draw.ellipse(
            (player_x, player_y, player_x + player_size, player_y + player_size), 
            fill="RED", 
            outline="WHITE"
        )
        
        # 3. Draw Debug Text (Optional)
        # draw.text((5, 5), f"X: {x_val}", fill="WHITE")
        # draw.text((5, 15), f"Y: {y_val}", fill="WHITE")

        # --- E. PUSH TO DISPLAY ---
        disp.ShowImage(image)
        
        # Small pause to prevent CPU overheating
        # Note: SPI screens update slowly, so this loop might feel like 10-15 FPS.
        # This is normal for Python SPI.
        
except KeyboardInterrupt:
    print("Exiting...")
    disp.module_exit()
    exit()
