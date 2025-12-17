import time
import hashlib
from cryptoauthlib import *

# --- SETUP ---
ATCA_SUCCESS = 0
cfg = cfg_ateccx08a_i2c_default()
cfg.atcai2c.bus = 1
cfg.atcai2c.address = 0xC0

def fix_device():
    if atcab_init(cfg) != ATCA_SUCCESS:
        print("❌ Chip not found. Check wiring.")
        return

    # 1. READ LOCK STATUS MANUALLY
    # We read the config zone to see the two lock bytes
    config_data = bytearray(128)
    atcab_read_config_zone(config_data)
    
    lock_config = config_data[87] # 0x00 = Locked
    lock_data = config_data[86]   # 0x00 = Locked

    print(f"--- STATUS CHECK ---")
    print(f"Config Zone: {'🔒 LOCKED' if lock_config == 0x00 else '🔓 UNLOCKED'}")
    print(f"Data Zone:   {'🔒 LOCKED' if lock_data == 0x00 else '🔓 UNLOCKED'}")

    # 2. DIAGNOSIS
    if lock_config == 0x00 and lock_data != 0x00:
        print("\n✅ DIAGNOSIS CORRECT: The 'Vault Door' (Data Zone) is open.")
        print("   The chip refuses to Generate Keys until you lock the Data Zone.")
        
        confirm = input("\nType 'LOCK' to lock the Data Zone and finish setup: ")
        if confirm == "LOCK":
            print("Locking Data Zone...")
            status = atcab_lock_data_zone()
            if status == ATCA_SUCCESS:
                print("✅ Data Zone LOCKED! The chip is now fully operational.")
            else:
                print(f"❌ Lock Failed (Error: {hex(status)})")
        else:
            print("Aborted.")
            return
    elif lock_data == 0x00:
        print("\nℹ️  Data Zone is already locked. The error might be something else.")

    # 3. FINAL TEST (Try GenKey again)
    print("\n--- RETRYING KEY GENERATION ---")
    public_key = bytearray(64)
    # Using '4' as the mode for GENKEY_MODE_PRIVATE to be safe
    status = atcab_genkey_base(4, 0, public_key)
    
    if status == ATCA_SUCCESS:
        print(f"🎉 SUCCESS! Generated Public Key: {public_key.hex().upper()[:20]}...")
    else:
        print(f"❌ Still failing. Error: {hex(status)}")

    atcab_release()

if __name__ == "__main__":
    fix_device()
