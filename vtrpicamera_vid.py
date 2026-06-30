from picamera2 import Picamera2
from picamera2.encoders import H264Encoder
# ~ from picamera2.encoders import MJPEGEncoder
from picamera2.outputs import FileOutput
from libcamera import controls
import time
import sys
import signal
from datetime import datetime
import os

TRIGGER = "/sys/class/leds/ACT/trigger"
BRIGHTNESS = "/sys/class/leds/ACT/brightness"
DELAY_ON = "/sys/class/leds/ACT/delay_on"
DELAY_OFF = "/sys/class/leds/ACT/delay_off"

DEFAULT_TRIGGER = "actpwr"

def set_trigger(trigger):
    with open(TRIGGER, "w") as f:
        f.write(trigger)


def cleanup():
    set_trigger(DEFAULT_TRIGGER)


def shutdown(sig, frame):
    cleanup()
    sys.exit(0)


signal.signal(signal.SIGINT, shutdown)
signal.signal(signal.SIGTERM, shutdown)

picam2 = Picamera2()

video_config = picam2.create_video_configuration(
    sensor={
        "output_size": (2028, 1520),   # true 2×2 binning, full FOV
        "bit_depth": 12
    },
    main={
        "size": (1014, 760),    # ISP downscale
        "format": "YUV420"
    },
    buffer_count=4,
    controls={
        "FrameRate": 30,
        "AeEnable": True,
        "AwbEnable": True,
        "ExposureTime": 30000,   # adjust to lighting
        "AnalogueGain": 3.5
    }
)

# for NoIR camera
# ~ video_config = picam2.create_video_configuration(
    # ~ sensor={
        # ~ "output_size": (2304, 1296),   # true 2×2 binning, full FOV
        # ~ "bit_depth": 10
    # ~ },
    # ~ main={
        # ~ "size": (1152, 648),    # ISP downscale
        # ~ "format": "YUV420"
    # ~ },
    # ~ buffer_count=4,
    # ~ controls={
        # ~ "FrameRate": 30,
        # ~ "AeEnable": True,
        # ~ "AwbEnable": True,
        # ~ "AfMode": controls.AfModeEnum.Continuous,
        # ~ "ExposureTime": 30000,   # adjust to lighting
        # ~ "AnalogueGain": 2.5
    # ~ }
# ~ )

picam2.configure(video_config)

encoder = H264Encoder(
    repeat=True,          # periodic I-frames
    iperiod = 3,
    framerate = 30,
    qp = 25             # low value means high quality, important lever
)
ts = datetime.now().strftime("%Y%m%d_%H%M%S")
destination = r"/media/vtrpicam2/vtrpiext"
if os.path.exists(destination):
    pass
else:
    destination = r"/home/vtrpicam2"
filename = os.path.join(destination,f"{ts}_video.h264")
output = FileOutput(filename)

# ~ encoder = MJPEGEncoder(
    # ~ bitrate = 20_000_000
# ~ )
# ~ output = FileOutput("video_mjpeg.avi")

try:
    picam2.start_recording(encoder, output)
except Exception as e:
    print("Camera failure:", e)
    sys.exit(1)


try:
    print("starting recording...")
    
    set_trigger("timer")
    # Blink: ON for 1 s, OFF for 4 s
    with open(TRIGGER, "w") as f:
        f.write("timer")
    with open(DELAY_ON, "w") as f:
        f.write("500")    # milliseconds
    with open(DELAY_OFF, "w") as f:
        f.write("4500")    # milliseconds
    
    time.sleep(660)     # record for 1 min
finally:
    picam2.stop_recording()
