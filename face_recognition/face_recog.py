import face_recognition
import cv2
import numpy as np

class FaceRecognizer:
    def __init__(self, known_faces):
        """
        known_faces: dict {name: image_file_path}
        """
        self.known_face_encodings = []
        self.known_face_names = []
        for name, img_path in known_faces.items():
            img = face_recognition.load_image_file(img_path)
            encoding = face_recognition.face_encodings(img)[0]
            self.known_face_encodings.append(encoding)
            self.known_face_names.append(name)

    def recognize(self, frame):
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        face_locations = face_recognition.face_locations(rgb_frame)
        face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)

        for face_encoding in face_encodings:
            matches = face_recognition.compare_faces(self.known_face_encodings, face_encoding)
            if True in matches:
                return self.known_face_names[matches.index(True)]
        return None
