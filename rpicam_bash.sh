#!/bin/bash

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PYTHON_SCRIPT="$SCRIPT_DIR/vtrpicamera_vid_hq_camera.py"
RECORD_TIME=600      # 10 minutes
PAUSE_TIME=60        # 1 minute

wait_for_camera() {
    while ! rpicam-hello --list-cameras 2>/dev/null | grep -q "Available cameras"; do
        echo "$(date) Waiting for camera..."
        sleep 5
    done
}

# ---- Block until camera appears ----
wait_for_camera


# ---- detect camera type ----
CAMERA=$(rpicam-hello --list-cameras | awk -F':' '/^[0-9]+ :/ {print $2}' | awk '{print $1}')

if [ "$CAMERA" = "imx477" ]; then
    PYTHON_SCRIPT="$SCRIPT_DIR/vtrpicamera_vid_hq_camera.py"
elif [ "$CAMERA" = "imx708_noir" ]; then
    PYTHON_SCRIPT="$SCRIPT_DIR/vtrpicamera_vid_noIR_camera.py"
elif [ "$CAMERA" = "imx219" ]; then
    PYTHON_SCRIPT="$SCRIPT_DIR/vtrpicamera_vid_noIR_camera2.py"
else
    echo "Unknown camera: $CAMERA"
    exit 1
fi

# ---- Main loop ----
RUNS=2
while true; d
    echo "$(date) Recording started"

    # start recorder
    sudo python3 "$PYTHON_SCRIPT" &
    PID=$!

    # wait for recording window
    sleep $RECORD_TIME

    # stop recorder politely
    kill $PID
    wait $PID 2>/dev/null

    echo "$(date) Recording stopped"

    # pause
    sleep $PAUSE_TIME

    # if camera disappeared, block again
    wait_for_camera
done
