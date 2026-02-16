import cv2
import time

from core.camera import open_camera, read_frame
from core.database import load_database
from core.recognizer import get_faces, find_match
from config import EVENT_LOG

# Load face database once
db = load_database()

# Open camera ONCE (not inside loop!)
cap = open_camera()

last_seen = {}


def log_event(name):
    with open(EVENT_LOG, "a") as f:
        f.write(f"{time.ctime()} - {name} detected\n")


print("✅ Kitchen Assistant Running")

while True:
    # Read safe frame
    frame = read_frame(cap)

    if frame is None:
        print("⚠️ Dropped frame")
        continue

    # Detect faces
    faces = get_faces(frame)

    for face in faces:
        box = face.bbox.astype(int)
        embedding = face.embedding

        name = find_match(embedding, db)

        # Draw UI box
        cv2.rectangle(frame, (box[0], box[1]), (box[2], box[3]), (0, 255, 0), 2)
        cv2.putText(frame, name, (box[0], box[1] - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

        # Log only once every 30s per person
        now = time.time()
        if name != "Unknown":
            if name not in last_seen or now - last_seen[name] > 30:
                log_event(name)
                print(f"👋 {name} entered kitchen")
                last_seen[name] = now

    cv2.imshow("Kitchen Assistant", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break


# Cleanup properly
cap.release()
cv2.destroyAllWindows()
print("🛑 Shutdown complete")
