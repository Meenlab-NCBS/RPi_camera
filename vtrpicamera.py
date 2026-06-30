from picamera2 import Picamera2
from picamera2.encoders import H264Encoder
from picamera2.outputs import FileOutput
import time

picam2 = Picamera2()

# Configure video mode
video_config = picam2.create_video_configuration(
    main={"size": (1014, 760)}
)
picam2.configure(video_config)

encoder = H264Encoder(bitrate=32_000_000)  # 32Mbps/4MBps
output = FileOutput("test.h264")

picam2.start_recording(encoder, output)

time.sleep(3600)  # record for 10 seconds

picam2.stop_recording()
