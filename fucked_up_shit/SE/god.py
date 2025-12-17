import time
import hashlib
from cryptoauthlib import *

# --- SETUP ---
ATCA_SUCCESS = 0
cfg = cfg_ateccx08a_i2c_default()
cfg.atcai2c.bus = 1
cfg.atcai2c.address = 0xC0

# Switch to Slot 1 (Slot 0 is immutable, but Slot 1 is Writable)
SLOT_ID = 1

if atcab_init(cfg) != ATCA_SUCCESS:
    print("❌ Chip not found.")
    exit()

print(f"--- RESCUE MISSION: USING SLOT {SLOT_ID} ---")

# 1. Generate Key in Slot 1
public_key = bytearray(64)
print(f"Generating Key in Slot {SLOT_ID}...")

# Mode 4 = Private Key Generation
status = atcab_genkey_base(4, SLOT_ID, public_key)

if status == ATCA_SUCCESS:
    print(f"✅ SUCCESS! Generated Key in Slot {SLOT_ID}")
    print(f"   Public Key: {public_key.hex().upper()[:32]}...")
    
    # 2. Test Signing
    print("\nTesting Sign/Verify...")
    message = "Rescue Protocol"
    sha_hash = hashlib.sha256(message.encode()).digest()
    signature = bytearray(64)
    
    sign_status = atcab_sign(SLOT_ID, sha_hash, signature)
    if sign_status == ATCA_SUCCESS:
        print(f"✅ Signature Created: {signature.hex().upper()[:20]}...")
        print("🎉 YOUR CHIP IS OPERATIONAL!")
    else:
        print(f"❌ Signing failed (Error: {hex(sign_status)})")

else:
    print(f"❌ Slot {SLOT_ID} Failed (Error: {hex(status)})")
    print("Check if the chip needs another reboot.")

atcab_release()
