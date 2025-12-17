import time
from cryptoauthlib import *

# --- 1. SETUP ---
ATCA_SUCCESS = 0
cfg = cfg_ateccx08a_i2c_default()
cfg.atcai2c.bus = 1
cfg.atcai2c.address = 0xC0

# --- 2. INIT ---
if atcab_init(cfg) != ATCA_SUCCESS:
    print("Failed to init.")
    exit()

# --- 3. READ LOCK STATUS ---
# We read the Configuration Zone to check the lock bytes.
# Byte 86 = LockValue (Data Zone Lock)
# Byte 87 = LockConfig (Config Zone Lock)
config_data = bytearray(128)
atcab_read_config_zone(config_data)

lock_config = config_data[87]
lock_data = config_data[86]

print("-" * 30)
print(f"SERIAL NUMBER: {config_data[0:9].hex().upper()}")
print("-" * 30)

# Check Config Zone (0x55 = Unlocked, 0x00 = Locked)
if lock_config == 0x55:
    print("🔓 CONFIG ZONE:  UNLOCKED (Writable)")
elif lock_config == 0x00:
    print("🔒 CONFIG ZONE:  LOCKED (ReadOnly)")
else:
    print(f"⚠️ CONFIG ZONE:  Unknown State ({hex(lock_config)})")

# Check Data Zone
if lock_data == 0x55:
    print("🔓 DATA ZONE:    UNLOCKED (Writable)")
elif lock_data == 0x00:
    print("🔒 DATA ZONE:    LOCKED (Secure)")
else:
    print(f"⚠️ DATA ZONE:    Unknown State ({hex(lock_data)})")

print("-" * 30)
atcab_release()
