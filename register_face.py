import cv2
import time
import numpy as np

from core.camera import open_camera
from core.recognizer import get_faces, normalize
from core.database import load_database, save_database

name = input("Enter name to register: ")

db = load_database()
cap = open_camera()

print("Hold still. Capturing face samples...")

samples = []
start_time = None
CAPTURE_SECONDS = 3

while True:
    ret, frame = cap.read()
    if not ret:
        continue

    faces = get_faces(frame)

    if faces:
        if start_time is None:
            start_time = time.time()

        elapsed = time.time() - start_time

        samples.append(faces[0].embedding)

        box = faces[0].bbox.astype(int)
        cv2.rectangle(frame, (box[0], box[1]), (box[2], box[3]), (0,255,0), 2)

        cv2.putText(frame, f"Capturing {elapsed:.1f}s",
                    (30,40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)

        if elapsed > CAPTURE_SECONDS:
            print(f"Captured {len(samples)} samples")

            avg_embedding = np.mean(samples, axis=0)

            # 🔴 FINAL NORMALIZATION (MOST IMPORTANT STEP)
            avg_embedding = normalize(avg_embedding)

            db[name] = avg_embedding
            save_database(db)

            print(f"{name} registered successfully!")
            break
    else:
        start_time = None
        samples = []
        cv2.putText(frame, "Show your face",
                    (30,40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,255), 2)

    cv2.imshow("Register Face", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
