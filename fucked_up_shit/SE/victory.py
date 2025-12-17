import time
from cryptoauthlib import *

# --- SETUP ---
ATCA_SUCCESS = 0
cfg = cfg_ateccx08a_i2c_default()
cfg.atcai2c.bus = 1
cfg.atcai2c.address = 0xC0

if atcab_init(cfg) != ATCA_SUCCESS:
    print("❌ Chip not found.")
    exit()

print("--- FINAL VERIFICATION ---")

# 1. Generate the Key (This failed before because of the reboot issue)
public_key = bytearray(64)
print("Attempting to Generate Key in Slot 0...")

# Mode 4 = Private Key Generation
status = atcab_genkey_base(4, 0, public_key)

if status == ATCA_SUCCESS:
    print("\n🎉 SUCCESS! IT WORKS!")
    print(f"Your Public Key: {public_key.hex().upper()[:32]}...")
    print("(You have successfully built a Hardware Root of Trust!)")
else:
    print(f"❌ Failed with Error: {hex(status)}")
    print("If this fails, check if the chip is definitely getting 3.3V.")

atcab_release()
