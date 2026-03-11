from picamera2 import Picamera2
from picamera2.encoders import H264Encoder
# ~ from picamera2.encoders import MJPEGEncoder
from picamera2.outputs import FileOutput
import time
import sys
import signal
from datetime import datetime

def shutdown(sig, _frame):
    picam2.stop_recording()
    sys.exit(0)
signal.signal(signal.SIGTERM, shutdown)
signal.signal(signal.SIGINT, shutdown)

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
        "AnalogueGain": 2.0
    }
)

picam2.configure(video_config)

encoder = H264Encoder(
    repeat=True,          # periodic I-frames
    iperiod = 3,
    framerate = 30,
    qp = 15             # low value means high quality, important lever
)
ts = datetime.now().strftime("%Y%m%d_%H%M%S")
filename = f"video_{ts}.h264"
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
    time.sleep(660)     # record for 1 min
finally:
    picam2.stop_recording()
