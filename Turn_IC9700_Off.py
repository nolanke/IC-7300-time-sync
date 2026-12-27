#!/usr/bin/python3
#
# Turns the Icom IC-9700 off over CI-V and checks that it did.
#
# Change these to match your setup:
serialport = "COM4"     # The radio's USB (A) port, e.g. COM4 or /dev/ttyUSB0
baudrate = 115200       # 19200, 38400, 57600 or 115200; as CI-V USB Baud Rate in the radio, or any if that is Auto
address = 0xA2          # The radio's CI-V address

import sys
import time
import serial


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
    if not answers(ser):
        print("The IC-9700 does not answer: it is off already, or not connected.")
        sys.exit(0)
    print("Sending the power OFF command...")
    ser.write(frame(0x18, 0x00))
    ser.flush()
    for _ in range(10):
        time.sleep(1)
        if not answers(ser):
            print("The IC-9700 is off.")
            sys.exit(0)
    sys.exit("The IC-9700 is still on.")
except serial.SerialException as e:
    sys.exit("Could not use %s: %s" % (serialport, e))
finally:
    ser.close()
