#!/bin/bash
CARD=$(arecord -l | awk '/AMS-22/ {gsub(":", "", $2); print $2; exit}')
DEVICE="plughw:${CARD},0"      # Change to your microphone device
OUTDIR="/opt/audio/recordings"

mkdir -p "$OUTDIR"
FILENAME="$OUTDIR/hydro_$(date +%Y%m%d_%H%M%S).flac"

while true; do
    # Check if the device exists
    if arecord -l | grep -q "AMS-22"; then
        echo "$(date): Microphone detected."

        sox -t alsa "$DEVICE" \
            -c 1 \
            -r 48000 \
            -b 24 \
            "$FILENAME" \
            trim 0 300 : newfile : restart

        echo "$(date): sox exited. Restarting in 5 seconds..."
        sleep 5

    else
        echo "$(date): Waiting for microphone..."
        sleep 5
    fi
done
