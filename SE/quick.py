# check_lock.py
import board, busio
from adafruit_atecc.adafruit_atecc import ATECC, _WAKE_CLK_FREQ

i2c = busio.I2C(board.SCL, board.SDA, frequency=_WAKE_CLK_FREQ)
atecc = ATECC(i2c, address=0x60)

print("Serial:", atecc.serial_number)
print("Locked?:", atecc.locked)
print("Random:", atecc.random(rnd_max=1024))

