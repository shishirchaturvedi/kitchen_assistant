import cv2

from core.camera import open_camera
from core.recognizer import get_faces, find_match
from core.database import load_database

db = load_database()
cap = open_camera()

while True:
    ret, frame = cap.read()
    if not ret:
        continue

    faces = get_faces(frame)

    for face in faces:
        name = find_match(face.embedding, db)

        box = face.bbox.astype(int)
        cv2.rectangle(frame, (box[0], box[1]), (box[2], box[3]), (0,255,0), 2)

        cv2.putText(frame, name,
                    (box[0], box[1]-10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (0,255,0),
                    2)

    cv2.imshow("Kitchen Assistant", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
