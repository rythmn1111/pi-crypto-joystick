import board
import busio
import time
from adafruit_atecc.adafruit_atecc import ATECC, _WAKE_CLK_FREQ

# 1. Setup I2C with correct timing
i2c = busio.I2C(board.SCL, board.SDA, frequency=_WAKE_CLK_FREQ)
atecc = ATECC(i2c, address=0x60)

print("--------------------------------")
print(f"ATECC Serial: {atecc.serial_number}")

# 2. Check Lock Status
if atecc.locked:
    print("✅ STATUS: Chip is LOCKED (Provisioning Successful).")
else:
    print("⚠️ STATUS: Chip is UNLOCKED.")
    print("Something went wrong. Do not proceed with key generation yet.")
    exit()

# 3. Generate Key (The Correct Way)
# We use Slot 0, which is configured as a Private Key slot by CFG_TLS
SLOT = 0

print("--------------------------------")
print(f"Generating Private Key in Slot {SLOT}...")

try:
    # CORRECT SYNTAX: We only pass the Slot ID. 
    # The library returns the key; we don't pass a buffer.
    public_key = atecc.gen_key(SLOT)
    
    print("✅ SUCCESS! Private Key generated internally.")
    print("--------------------------------")
    print("Your Public Key (Share this with anyone):")
    print(public_key.hex())
    print("--------------------------------")
    
except Exception as e:
    print(f"❌ Error during generation: {e}")
