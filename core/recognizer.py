import numpy as np
from insightface.app import FaceAnalysis

# Load InsightFace once
app = FaceAnalysis(name="buffalo_l")
app.prepare(ctx_id=0)

def normalize(v):
    """L2 normalize embedding (CRITICAL)."""
    return v / np.linalg.norm(v)

def get_faces(frame):
    if frame is None:
        return []

    faces = app.get(frame)

    for f in faces:
        f.embedding = normalize(f.embedding)

    return faces


def find_match(embedding, db, threshold=0.38):
    """
    Compare normalized embeddings using cosine similarity.
    """
    best_name = "Unknown"
    best_score = -1

    for name, saved_embedding in db.items():
        score = np.dot(embedding, saved_embedding)

        print(f"Compare {name}: {score:.3f}")

        if score > best_score:
            best_score = score
            best_name = name

    print(f"Best score: {best_score:.3f}")

    if best_score > threshold:
        return best_name
    else:
        return "Unknown"
