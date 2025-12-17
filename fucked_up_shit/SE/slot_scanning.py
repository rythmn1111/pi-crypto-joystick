import time
from cryptoauthlib import *

# --- SETUP ---
ATCA_SUCCESS = 0
cfg = cfg_ateccx08a_i2c_default()
cfg.atcai2c.bus = 1
cfg.atcai2c.address = 0xC0

def scan_slots():
    if atcab_init(cfg) != ATCA_SUCCESS:
        print("❌ Chip not found.")
        return

    print("--- 🔍 SEARCHING FOR AN OPEN SLOT ---")
    print("(This tries to generate a key in every slot. Ignore the errors.)")
    print("-" * 40)

    found_slot = -1
    public_key = bytearray(64)

    # We check slots 0 to 15
    for slot_id in range(16):
        # Try to generate a key (Mode 4 = Private Key Gen)
        status = atcab_genkey_base(4, slot_id, public_key)
        
        if status == ATCA_SUCCESS:
            print(f"✅ SLOT {slot_id}: SUCCESS! (This is your working slot)")
            found_slot = slot_id
            # We stop at the first one we find to save time
            break 
        else:
            print(f"❌ Slot {slot_id}: Failed ({hex(status)})")

    print("-" * 40)
    if found_slot != -1:
        print(f"🎉 VICTORY! Use SLOT {found_slot} for your project.")
        print(f"   Update your scripts to set 'SLOT_ID = {found_slot}'")
    else:
        print("⚠️  No open slots found. (This is rare, check power/wiring).")

    atcab_release()

if __name__ == "__main__":
    scan_slots()
