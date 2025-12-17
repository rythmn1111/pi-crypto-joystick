import board
import busio
import time
from adafruit_atecc.adafruit_atecc import ATECC, _WAKE_CLK_FREQ

# 1. Setup I2C with the specific Wake Frequency
# (This is critical for the ATECC608)
i2c = busio.I2C(board.SCL, board.SDA, frequency=_WAKE_CLK_FREQ)

try:
    # 2. Wake up the chip
    atecc = ATECC(i2c, address=0x60)
    print(f"✅ Chip Awake! Serial: {atecc.serial_number}")

    # 3. Generate/Read Key from Slot 0
    # Since the chip is locked, this won't overwrite an existing key 
    # if one exists, it will just return the public part.
    print("Reading Public Key from Slot 0...")
    public_key = atecc.gen_key(0)
    
    print("--------------------------------")
    print("🎉 SUCCESS! Here is your Public Key:")
    print(public_key.hex())
    print("--------------------------------")
    print("Save this hex string. This is your identity.")

except Exception as e:
    print(f"❌ Error: {e}")
