import time
from cryptoauthlib import *

# --- SETUP ---
ATCA_SUCCESS = 0
cfg = cfg_ateccx08a_i2c_default()
cfg.atcai2c.bus = 1
cfg.atcai2c.address = 0xC0

def print_config_byte(name, byte_val):
    # Helper to print HEX clearly
    print(f"   {name}: {hex(byte_val)} ({bin(byte_val)})")

if atcab_init(cfg) != ATCA_SUCCESS:
    print("❌ Chip not found.")
    exit()

print("--- 🕵️ DIAGNOSTIC REPORT ---")

# 1. READ CONFIGURATION ZONE
config_data = bytearray(128)
status = atcab_read_config_zone(config_data)

if status != ATCA_SUCCESS:
    print(f"❌ Failed to read Config Zone. Error: {hex(status)}")
    exit()

# 2. ANALYZE LOCK STATUS
lock_config = config_data[87]
lock_data = config_data[86]

print(f"1. LOCK STATUS:")
print(f"   Config Zone: {'🔒 LOCKED' if lock_config == 0x00 else '🔓 UNLOCKED (0x55)'}")
print(f"   Data Zone:   {'🔒 LOCKED' if lock_data == 0x00 else '🔓 UNLOCKED (0x55)'}")

# 3. ANALYZE SLOT PERMISSIONS
# SlotConfig is 2 bytes per slot.
# Slot 0 is at index 20, 21. Slot 1 is at index 22, 23.
slot0_conf = (config_data[21] << 8) | config_data[20]
slot1_conf = (config_data[23] << 8) | config_data[22]

print(f"\n2. SLOT PERMISSIONS:")
print(f"   [Slot 0] Config: {hex(slot0_conf)}")
if slot0_conf & 0x8000: # Encrypted Write?
    print("      - Write: Requires Encryption/Auth (Cannot GenKey easily)")
elif (slot0_conf & 0x000F) == 0: # Is it '0'?
    print("      - Write: Forbidden (Read-Only)")
else:
    print("      - Write: Enabled")

print(f"   [Slot 1] Config: {hex(slot1_conf)}")
if slot1_conf & 0x8000:
    print("      - Write: Requires Encryption/Auth")
else:
    print("      - Write: Enabled")

# 4. TRY TO *USE* SLOT 0 (Instead of Overwriting it)
print(f"\n3. FUNCTIONAL TEST (Signing):")
print("   Trying to SIGN with Slot 0 (No GenKey, just Sign)...")

message = b"Test Message"
digest = bytearray(32) # Simple 32-byte empty digest for testing
signature = bytearray(64)

# Try to Sign
sign_status = atcab_sign(0, digest, signature)

if sign_status == ATCA_SUCCESS:
    print("   ✅ SUCCESS! Slot 0 can Sign.")
    print("   (This means your chip is WORKING, you just can't overwrite the key!)")
    print(f"   Signature: {signature.hex().upper()[:20]}...")
else:
    print(f"   ❌ Sign Failed (Error: {hex(sign_status)})")

atcab_release()
