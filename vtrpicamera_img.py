from picamera2 import Picamera2
from picamera2.encoders import JpegEncoder
from picamera2.outputs import FileOutput
import time
import os

OUTDIR = "/home/vtrpicamera2/frames"
os.makedirs(OUTDIR, exist_ok=True)

picam2 = Picamera2()

still_config = picam2.create_video_configuration(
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
        "AeEnable": False,
        "AwbEnable": False,
        "ExposureTime": 20000,   # adjust to lighting
        "AnalogueGain": 2.0
    }
)

picam2.configure(still_config)

encoder = JpegEncoder(
    q=70   # compression control (lower = smaller + more artifacts)
)

output = FileOutput(
    os.path.join(OUTDIR, "frame_%06d.jpg")
)

picam2.start_recording(encoder, output)

try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    pass
finally:
    picam2.stop_recording()
