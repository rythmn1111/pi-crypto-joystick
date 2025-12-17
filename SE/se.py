import board
import busio
from adafruit_atecc.adafruit_atecc import ATECC

print("Checking Crypto Chip Status...")

# 1. Setup I2C
i2c = busio.I2C(board.SCL, board.SDA)

try:
    # 2. Initialize the Chip at address 0x60
    atecc = ATECC(i2c, address=0x60)

    print("--------------------------------")
    print(f"Serial Number: {atecc.serial_number}")
    print("--------------------------------")
    
    # 3. Check Lock Status (Using the correct property)
    is_locked = atecc.locked
    print(f"🔒 Chip Locked? : {is_locked}")
    print("--------------------------------")

    if not is_locked:
        print("⚠️  This chip is UNLOCKED (Factory Fresh).")
        print("   It acts like a blank slate. To use it for secure")
        print("   storage, you will eventually need to 'Lock' it.")
    else:
        print("✅ This chip is LOCKED and ready for production use.")

except AttributeError:
    # Fallback if the library version is very old or different
    print("❌ Error: Could not read lock status.")
    print("Try running: dir(atecc) to see available options.")
except Exception as e:
    print(f"❌ Error: {e}")
