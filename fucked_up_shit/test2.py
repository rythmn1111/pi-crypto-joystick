import time
from cryptoauthlib import *

ATCA_SUCCESS = 0

# --- SETUP ---
cfg = cfg_ateccx08a_i2c_default()
cfg.atcai2c.bus = 1
cfg.atcai2c.address = 0xC0

# --- INITIALIZE ---
if atcab_init(cfg) != ATCA_SUCCESS:
    print("Init Failed!")
    exit()

# --- CHECK LOCK STATUS ---
is_locked = False
lock_status = boolean() # Variable to hold the result

# Check Config Zone
if atcab_is_locked(LOCK_ZONE_CONFIG, lock_status) == ATCA_SUCCESS:
    print(f"Config Zone Locked? : {lock_status.value}")
else:
    print("Error reading Config Lock status")

# Check Data Zone
if atcab_is_locked(LOCK_ZONE_DATA, lock_status) == ATCA_SUCCESS:
    print(f"Data Zone Locked?   : {lock_status.value}")
else:
    print("Error reading Data Lock status")

atcab_release()
