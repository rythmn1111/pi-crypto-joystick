import time
from cryptoauthlib import *

# --- FIX: Define the constant manually ---
ATCA_SUCCESS = 0

# --- 1. SETUP ---
# Use the generic "x08a" configuration
cfg = cfg_ateccx08a_i2c_default()

# Configure for Raspberry Pi I2C Bus 1
cfg.atcai2c.bus = 1
cfg.atcai2c.address = 0xC0  # (0x60 shifted left by 1)

# --- 2. INITIALIZE ---
print("Waking up the chip...")
if atcab_init(cfg) != ATCA_SUCCESS:
    print("Error: Could not talk to the chip. Check wiring!")
    exit()

# --- 3. READ SERIAL NUMBER ---
# The chip has a unique 9-byte ID
serial_num = bytearray(9)
if atcab_read_serial_number(serial_num) == ATCA_SUCCESS:
    print(f"SUCCESS! Unique ID: {serial_num.hex().upper()}")
else:
    print("Failed to read serial number.")

# --- 4. RANDOM NUMBER (The 'True' Randomness) ---
random_num = bytearray(32)
atcab_random(random_num)
print(f"Random Entropy: {random_num.hex()}")

# Release the device
atcab_release()
