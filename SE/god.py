# provision_once.py
import board, busio
from adafruit_atecc.adafruit_atecc import ATECC, CFG_TLS, _WAKE_CLK_FREQ  # API docs :contentReference[oaicite:1]{index=1}

SLOT = 0  # 0-4

i2c = busio.I2C(board.SCL, board.SDA, frequency=_WAKE_CLK_FREQ)
atecc = ATECC(i2c, address=0x60)

print("ATECC serial:", atecc.serial_number)

if not atecc.locked:
    print("Writing CFG_TLS...")
    atecc.write_config(CFG_TLS)
    print("Locking config+data+otp (permanent)...")
    atecc.lock_all_zones()

# Generate a private key in SLOT and read its public key (64 bytes: X||Y)
pub = bytearray(64)
atecc.gen_key(pub, SLOT, private_key=True)  # gen_key signature :contentReference[oaicite:2]{index=2}

print("Public key (hex, 64 bytes X||Y):")
print(pub.hex())

