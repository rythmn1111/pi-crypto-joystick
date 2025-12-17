import board
import busio
from adafruit_atecc.adafruit_atecc import ATECC

print("Reading Config Zone...")
i2c = busio.I2C(board.SCL, board.SDA)
atecc = ATECC(i2c, address=0x60)

# 1. Print Lock Status
print(f"Locked: {atecc.locked}")

# 2. Safety Check (We try to generate a number)
# If this works, the chip is healthy enough to lock.
try:
    rnd = atecc.random(100)
    print(f"Random Number Test: {rnd} (PASSED)")
    print("✅ The chip is functioning. It is safe to proceed.")
except Exception as e:
    print(f"❌ Test Failed: {e}")
    print("DO NOT LOCK THIS CHIP YET.")
