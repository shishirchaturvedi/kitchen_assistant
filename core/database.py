import os
import pickle

DB_PATH = "data/faces.pkl"

def load_database():
    if not os.path.exists(DB_PATH):
        print("⚠️ No face database found")
        return {}

    with open(DB_PATH, "rb") as f:
        db = pickle.load(f)

    print(f"✅ Loaded users: {list(db.keys())}")
    return db


def save_database(db):
    os.makedirs("data", exist_ok=True)

    with open(DB_PATH, "wb") as f:
        pickle.dump(db, f)

    print("💾 Database saved")
