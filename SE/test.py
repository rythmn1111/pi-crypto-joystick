import board
import busio
import time
# We MUST import _WAKE_CLK_FREQ to talk to the chip reliably
from adafruit_atecc.adafruit_atecc import ATECC, _WAKE_CLK_FREQ

# 1. Setup I2C with the specific Wake Frequency (CRITICAL STEP)
# If you leave out 'frequency=', the chip usually won't wake up.
i2c = busio.I2C(board.SCL, board.SDA, frequency=_WAKE_CLK_FREQ)

try:
    # 2. Initialize
    atecc = ATECC(i2c, address=0x60)
    print(f"✅ Chip Awake! Serial: {atecc.serial_number}")

    # 3. Generate Key in Slot 0
    # (Since you locked it, we just ask for the key in Slot 0)
    print("Generating/Reading Public Key from Slot 0...")
    public_key = atecc.gen_key(0)
    
    print("--------------------------------")
    print("SUCCESS! Here is your Public Key:")
    print(public_key.hex())
    print("--------------------------------")

except OSError:
    print("❌ Error: Chip did not respond (I/O Error).")
    print("Try running 'sudo i2cdetect -y 1' to check wiring.")
except Exception as e:
    print(f"❌ Error: {e}")
