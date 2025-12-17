import board
import busio
import time
from adafruit_atecc.adafruit_atecc import ATECC, _WAKE_CLK_FREQ

print("Attempting to wake chip...")

# 1. We MUST use the specific wake frequency
# This is the "secret knock" that wakes the chip up
i2c = busio.I2C(board.SCL, board.SDA, frequency=_WAKE_CLK_FREQ)

try:
    # 2. Initialize
    atecc = ATECC(i2c, address=0x60)
    
    print("--------------------------------")
    print("✅ SUCCESS! The chip is awake and talking.")
    print(f"Serial Number: {atecc.serial_number}")
    print("--------------------------------")

except OSError:
    print("❌ Chip refused to wake up.")
    print("Did you physically unplug the Pi? A reboot is not enough.")
except Exception as e:
    print(f"❌ Error: {e}")
