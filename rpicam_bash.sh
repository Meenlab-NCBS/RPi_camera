#!/bin/bash

PYTHON_SCRIPT="/home/vtrpicam2/vtrpicamera_vid.py"
GPIO_PIN=17          # BCM numbering
RECORD_TIME=600      # 10 minutes
PAUSE_TIME=60        # 1 minute

wait_for_camera() {
    while ! rpicam-hello --list-cameras 2>/dev/null | grep -q "Available cameras"; do
        echo "$(date) Waiting for camera..."
        sleep 5
    done
}

# ---- GPIO setup ----
echo $GPIO_PIN > /sys/class/gpio/export 2>/dev/null
echo out > /sys/class/gpio/gpio$GPIO_PIN/direction
echo 0 > /sys/class/gpio/gpio$GPIO_PIN/value

# ---- Block until camera appears ----
wait_for_camera

# ---- Main loop ----
RUNS=2
# while true; do
for ((i=1; i<=RUNS; i++)); do
    echo "$(date) Recording started"

    # GPIO ON
    echo 1 > /sys/class/gpio/gpio$GPIO_PIN/value

    # start recorder
    sudo python3 "$PYTHON_SCRIPT" &
    PID=$!

    # wait for recording window
    sleep $RECORD_TIME

    # stop recorder politely
    kill $PID
    wait $PID 2>/dev/null

    # GPIO OFF
    echo 0 > /sys/class/gpio/gpio$GPIO_PIN/value
    echo "$(date) Recording stopped"

    # pause
    sleep $PAUSE_TIME

    # if camera disappeared, block again
    wait_for_camera
done
