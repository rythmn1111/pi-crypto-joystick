import time
from cryptoauthlib import *

ATCA_SUCCESS = 0
cfg = cfg_ateccx08a_i2c_default()
cfg.atcai2c.bus = 1
cfg.atcai2c.address = 0xC0

if atcab_init(cfg) != ATCA_SUCCESS:
    print("❌ Chip not found.")
    exit()

print("--- 🎲 TRUE RANDOM NUMBER GENERATOR TEST ---")
print("This chip is now a dedicated Entropy Source.")

# The chip uses thermal noise to generate true randomness.
# This works regardless of Key Configuration.
random_data = bytearray(32)
status = atcab_random(random_data)

if status == ATCA_SUCCESS:
    print("\n✅ SUCCESS! Generated 32 bytes of True Entropy:")
    print(f"   {random_data.hex()}")
    print("\nYou can use this chip to seed Python's random number generator securely.")
else:
    print(f"❌ Random Failed (Error: {hex(status)})")

atcab_release()
