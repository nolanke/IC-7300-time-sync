#!/usr/bin/python3
#
# Turns the Icom IC-9700 on over CI-V and checks that it answers.
# Based on IC-7300 time sync by Kevin Loughin, KB9RLW.
#
# Change these to match your setup:
serialport = "COM4"     # The radio's USB (A) port, e.g. COM4 or /dev/ttyUSB0
baudrate = 115200       # 19200, 38400, 57600 or 115200; as CI-V USB Baud Rate in the radio, or any if that is Auto
address = 0xA2          # The radio's CI-V address

import sys
import time
import serial

# The radio sleeps, so FE has to be repeated first: 119 times at 115200 baud, fewer at
# lower rates (IC-9700 CI-V Reference Guide, note 4 of the command table).
WAKEUP = bytes([0xFE]) * max(25, baudrate * 150 // 115200)
STARTS = 30             # Seconds that the radio may take to start


def frame(*data):
    return bytes([0xFE, 0xFE, address, 0xE0, *data, 0xFD])


def answers(ser):
    """Asks the radio for its ID (19 00): True if it is on."""
    ser.reset_input_buffer()
    ser.write(frame(0x19, 0x00))
    return bytes([0xFE, 0xFE, 0xE0, address, 0x19, 0x00]) in ser.read(100)


ser = serial.Serial(timeout=0.5)
ser.port, ser.baudrate = serialport, baudrate
ser.dtr = ser.rts = False       # Off before the port opens: with USB SEND set, these lines would make the radio transmit
try:
    ser.open()
    if answers(ser):
        print("The IC-9700 is on already.")
        sys.exit(0)
    print("Sending the power ON command...")
    ser.write(WAKEUP + frame(0x18, 0x01))
    ser.flush()
    end = time.monotonic() + STARTS
    while time.monotonic() < end:
        if answers(ser):
            print("The IC-9700 is on.")
            sys.exit(0)
    sys.exit("No answer after %d seconds. Is it connected, does it have power, and is %s the right port?" % (STARTS, serialport))
except serial.SerialException as e:
    sys.exit("Could not use %s: %s" % (serialport, e))
finally:
    ser.close()
