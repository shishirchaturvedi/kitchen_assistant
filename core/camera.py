import cv2
import time

def open_camera(index=0):
    cap = cv2.VideoCapture(index, cv2.CAP_AVFOUNDATION)  # macOS backend

    if not cap.isOpened():
        raise RuntimeError("❌ Cannot open camera")

    # Force consistent resolution
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    print("📷 Warming up camera...")
    time.sleep(1.5)  # mac camera needs warmup

    return cap


def read_frame(cap, retries=5):
    """
    Safely read a frame. Retry if macOS gives empty frame.
    """
    for _ in range(retries):
        ret, frame = cap.read()

        if ret and frame is not None:
            return frame

        time.sleep(0.05)

    return None
