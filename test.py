import time
import board
import busio
from adafruit_ads1x15.ads1115 import ADS1115
from adafruit_ads1x15.analog_in import AnalogIn
from gpiozero import Button

# 1. Setup I2C
i2c = busio.I2C(board.SCL, board.SDA)

# 2. Setup ADS1115
ads = ADS1115(i2c)

# 3. Define the Joystick Axes
# FIX: We are using 0 and 1 directly instead of ADS.P0
chan_x = AnalogIn(ads, 0) # VRX -> A0
chan_y = AnalogIn(ads, 1) # VRY -> A1

# 4. Setup the Switch
btn = Button(26) 

print("Move the joystick! Press Ctrl+C to exit.")

while True:
    x_val = chan_x.value
    y_val = chan_y.value
    clicked = "CLICKED!" if btn.is_pressed else "Open"

    print(f"X: {x_val} | Y: {y_val} | Button: {clicked}")
    time.sleep(0.1)
