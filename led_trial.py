import time
import signal
import sys

TRIGGER = "/sys/class/leds/ACT/trigger"
BRIGHTNESS = "/sys/class/leds/ACT/brightness"

DEFAULT_TRIGGER = "actpwr"


def set_trigger(trigger):
    with open(TRIGGER, "w") as f:
        f.write(trigger)


def led_on():
    with open(BRIGHTNESS, "w") as f:
        f.write("1")


def led_off():
    with open(BRIGHTNESS, "w") as f:
        f.write("0")


def cleanup():
    led_off()
    set_trigger(DEFAULT_TRIGGER)


def shutdown(sig, frame):
    cleanup()
    sys.exit(0)


signal.signal(signal.SIGINT, shutdown)
signal.signal(signal.SIGTERM, shutdown)

try:
    set_trigger("none")

    led_on()
    time.sleep(5)

    led_off()
    time.sleep(5)

    led_on()
    time.sleep(5)

    led_off()
    time.sleep(5)

finally:
    cleanup()#!/usr/bin/env python3

import time
import signal
import sys

TRIGGER = "/sys/class/leds/ACT/trigger"
BRIGHTNESS = "/sys/class/leds/ACT/brightness"

DEFAULT_TRIGGER = "actpwr"


def set_trigger(trigger):
    with open(TRIGGER, "w") as f:
        f.write(trigger)


def led_on():
    with open(BRIGHTNESS, "w") as f:
        f.write("1")


def led_off():
    with open(BRIGHTNESS, "w") as f:
        f.write("0")


def cleanup():
    led_off()
    set_trigger(DEFAULT_TRIGGER)


def shutdown(sig, frame):
    cleanup()
    sys.exit(0)


signal.signal(signal.SIGINT, shutdown)
signal.signal(signal.SIGTERM, shutdown)

try:
    set_trigger("none")

    led_on()
    time.sleep(5)

    led_off()
    time.sleep(5)

    led_on()
    time.sleep(5)

    led_off()
    time.sleep(5)

finally:
    cleanup()
