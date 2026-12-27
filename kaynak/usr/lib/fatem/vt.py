#!/usr/bin/python3
# Açılış ekranını kapatıp masaüstünün konsoluna geçer
import fcntl, struct, subprocess, time
subprocess.run(['plymouth', 'quit'], timeout=8)
try:
    with open('/dev/tty1', 'wb') as t:
        fcntl.ioctl(t, 0x4B3A, 0)                                 # KDSETMODE: KD_TEXT
        fcntl.ioctl(t, 0x5602, struct.pack('bbhhh', 0, 0, 0, 0, 0))  # VT_SETMODE: VT_AUTO
    with open('/dev/tty0', 'wb') as t: fcntl.ioctl(t, 0x5606, 7)  # VT_ACTIVATE (beklemeden)
except OSError as e: print(e)
time.sleep(.2)
