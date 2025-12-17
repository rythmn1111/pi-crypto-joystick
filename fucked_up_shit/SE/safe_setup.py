import time
import hashlib
from cryptoauthlib import *

# --- 0. CONSTANTS & SETUP ---
ATCA_SUCCESS = 0
# We don't need LOCK_ZONE_CONFIG anymore because we are reading manually

cfg = cfg_ateccx08a_i2c_default()
cfg.atcai2c.bus = 1
cfg.atcai2c.address = 0xC0

# --- THE "SAFE" DEVELOPER CONFIGURATION MAP (128 Bytes) ---
# Slot 0-7:  ECC Private Keys (For signing)
# Slot 8-15: Data Storage (Read/Write allowed)
DEV_CONFIG = bytearray([
    0x01, 0x23, 0x00, 0x00, 0x00, 0x00, 0x60, 0x01, # 00-07
    0x00, 0x00, 0x00, 0x00, 0xEE, 0x00, 0x01, 0x00, # 08-15
    0xC0, 0x00, 0x55, 0x00, 0x8F, 0x20, 0xC4, 0x8F, # 16-23
    0x8F, 0x8F, 0x8F, 0x8F, 0x8F, 0x8F, 0x0F, 0x0F, # 24-31
    0x8F, 0x0F, 0x8F, 0x0F, 0x8F, 0x0F, 0x00, 0x00, # 32-39
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, # 40-47
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0xFF, 0xFF, # 48-55
    0x00, 0x00, 0x00, 0x00, 0x33, 0x00, 0x33, 0x00, # 56-63
    0x33, 0x00, 0x1C, 0x00, 0x1C, 0x00, 0x1C, 0x00, # 64-71
    0x1C, 0x00, 0x1C, 0x00, 0x3C, 0x00, 0x3C, 0x00, # 72-79
    0x3C, 0x00, 0x3C, 0x00, 0x3C, 0x00, 0x3C, 0x00, # 80-87
    0x3C, 0x00, 0x3C, 0x00                          # 88-91
] + [0xFF]*36)

def run_safe_setup():
    if atcab_init(cfg) != ATCA_SUCCESS:
        print("❌ CRITICAL: Chip not found. Check wiring.")
        return

    # --- STEP 1: SAFETY CHECK (MANUAL METHOD) ---
    # Instead of asking 'is_locked()', we look at the lock byte directly.
    # Byte 87 in Config Zone: 0x55 = Unlocked, 0x00 = Locked
    current_config = bytearray(128)
    atcab_read_config_zone(current_config)
    
    lock_byte = current_config[87]
    is_locked = (lock_byte == 0x00)
    
    if not is_locked:
        print("\n⚠️  WARNING: You are about to LOCK the Configuration Zone.")
        print("   - This enables the Security Features (Keys, Signing, RNG).")
        print("   - This writes the 'Developer Standard' configuration.")
        print("   - This cannot be undone.")
        
        confirm = input("Type 'AGREE' to proceed with locking: ")
        if confirm != "AGREE":
            print("❌ Aborted.")
            return

        print("Writing Configuration...")
        atcab_write_config_zone(DEV_CONFIG)
        
        print("Locking Config Zone...")
        if atcab_lock_config_zone() != ATCA_SUCCESS:
            print("❌ Lock Failed! Do not proceed.")
            return
        print("✅ Config Zone LOCKED! (Device is now Secure)")
    else:
        print("ℹ️  Device is already locked. Proceeding to Key Gen...")

    # --- STEP 2: GENERATE KEYS ---
    public_key = bytearray(64)
    print("\n🔑 Generating Key Pair in Slot 0...")
    
    # Try generic name first, fallback if needed
    try:
        mode = GENKEY_MODE_PRIVATE
    except NameError:
        mode = 4 # Raw value for Private Mode

    atcab_genkey_base(mode, 0, public_key)
    print(f"   My Public Key: {public_key.hex().upper()[:20]}... (truncated)")

    # --- STEP 3: SIGNING DEMO ---
    message = "Project X Authorization"
    print(f"\n📝 Message to sign: '{message}'")
    sha_hash = hashlib.sha256(message.encode()).digest()
    
    signature = bytearray(64)
    atcab_sign(0, sha_hash, signature)
    print(f"✍️  Signature Generated: {signature.hex().upper()[:20]}...")

    # --- STEP 4: VERIFY DEMO ---
    print("\n🔍 Verifying Signature...")
    verify_status = atcab_verify_extern(sha_hash, signature, public_key)
    
    if verify_status == ATCA_SUCCESS:
        print("✅ VERIFIED: The signature is VALID!")
    else:
        print("❌ Verification Failed.")

    atcab_release()

if __name__ == "__main__":
    run_safe_setup()
