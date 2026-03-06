# app.py

from flask import Flask, request, jsonify, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from flask_bcrypt import Bcrypt
from flask_jwt_extended import (
    JWTManager,
    create_access_token,
    jwt_required,
    get_jwt_identity
)
import numpy as np

from datetime import timedelta
from dotenv import load_dotenv
from urllib.parse import quote_plus
import os
from werkzeug.utils import secure_filename

# ------------------------------
# ML IMPORTS (ONLY CONNECTORS)
# ------------------------------
from ml.face_crop import crop_faces_from_image
from ml.face_embed import get_embedding
from ml.face_group import is_same_person

# ------------------------------
# ENV & APP INIT
# ------------------------------
load_dotenv()

app = Flask(__name__)
print("🔥 APP.PY RUNNING 🔥")

app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY")
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours=1)
FRONTEND_URL = os.getenv("FRONTEND_URL")
CORS(
    app,
    resources={r"/*": {"origins": FRONTEND_URL}},
    supports_credentials=True
)

jwt = JWTManager(app)
bcrypt = Bcrypt(app)

# ------------------------------
# DATABASE CONFIG
# ------------------------------
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = quote_plus(os.getenv("DB_PASSWORD"))
DB_HOST = os.getenv("DB_HOST")
DB_NAME = os.getenv("DB_NAME")

app.config["SQLALCHEMY_DATABASE_URI"] = (
    f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

# ------------------------------
# UPLOAD CONFIG
# ------------------------------
UPLOAD_FOLDER = "uploads/events"
USER_UPLOAD_FOLDER = "uploads/user_temp"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(USER_UPLOAD_FOLDER, exist_ok=True)

# ------------------------------
# MODELS
# ------------------------------
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)

class Event(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    created_by = db.Column(db.Integer, db.ForeignKey("user.id"))
    created_at = db.Column(db.DateTime, server_default=db.func.now())

class EventImage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey("event.id"))
    image_path = db.Column(db.String(300), nullable=False)

with app.app_context():
    db.create_all()

# ------------------------------
# AUTH ROUTES
# ------------------------------
@app.route("/register", methods=["POST"])
def register():
    data = request.get_json()
    email = data.get("email")
    password = data.get("password")

    if User.query.filter_by(email=email).first():
        return jsonify({"error": "Email already exists"}), 409

    hashed = bcrypt.generate_password_hash(password).decode("utf-8")
    user = User(email=email, password=hashed)

    db.session.add(user)
    db.session.commit()

    return jsonify({"message": "Registered successfully"}), 201


@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    user = User.query.filter_by(email=data.get("email")).first()

    if not user or not bcrypt.check_password_hash(user.password, data.get("password")):
        return jsonify({"error": "Invalid credentials"}), 401

    token = create_access_token(identity=str(user.id))
    return jsonify({"token": token}), 200


@app.route("/profile", methods=["GET"])
@jwt_required()
def profile():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)

    return jsonify({
        "id": user.id,
        "email": user.email
    })


# ------------------------------
# CREATE EVENT + IMAGE UPLOAD
# ------------------------------
@app.route("/events/create", methods=["POST"])
@jwt_required()
def create_event():
    user_id = int(get_jwt_identity())
    event_name = request.form.get("eventName")
    images = request.files.getlist("images")

    if not event_name or not images:
        return jsonify({"error": "Event name & images required"}), 400

    event = Event(name=event_name, created_by=user_id)
    db.session.add(event)
    db.session.commit()

    event_folder = os.path.join(UPLOAD_FOLDER, str(event.id))
    os.makedirs(event_folder, exist_ok=True)

    for img in images:
        safe_name = secure_filename(img.filename)
        path = os.path.join(event_folder, safe_name)
        img.save(path)

        db.session.add(EventImage(
            event_id=event.id,
            image_path=path
        ))

    db.session.commit()

    faces_folder = os.path.join(event_folder, "faces")
    os.makedirs(faces_folder, exist_ok=True)

    total_faces = 0
    for img in images:
        safe_name = secure_filename(img.filename)
        image_path = os.path.join(event_folder, safe_name)
        count = crop_faces_from_image(image_path, faces_folder)
        total_faces += count
    return jsonify({
        "message": "Event created & faces prepared",
        "eventId": event.id,
        "total_faces": total_faces
    }), 201


# ------------------------------
# GET EVENTS (DASHBOARD)
# ------------------------------
@app.route("/events", methods=["GET"])
@jwt_required()
def get_events():
    user_id = int(get_jwt_identity())

    events = (
        Event.query
        .filter_by(created_by=user_id)
        .order_by(Event.created_at.desc())
        .all()
    )

    return jsonify([
        {
            "id": e.id,
            "name": e.name,
            "date": e.created_at.strftime("%d %b %Y"),
            "status": "Ready"
        }
        for e in events
    ])


# ------------------------------
# PREPARE EVENT FACES (RUN ONCE)
# ------------------------------
@app.route("/events/<int:event_id>/prepare-faces", methods=["POST"])
@jwt_required()
def prepare_event_faces(event_id):

    event_folder = os.path.join(UPLOAD_FOLDER, str(event_id))
    faces_folder = os.path.join(event_folder, "faces")
    os.makedirs(faces_folder, exist_ok=True)

    images = EventImage.query.filter_by(event_id=event_id).all()

    total_faces = 0

    for img in images:
        count = crop_faces_from_image(img.image_path, faces_folder)
        total_faces += count
    
    return jsonify({
        "message": "Event faces prepared",
        "total_faces": total_faces
    }), 200


# ------------------------------
# FIND MY PHOTOS (FINAL FEATURE)
# ------------------------------
@app.route("/events/<int:event_id>/photos/<path:filename>", methods=["GET"])
def get_event_photo(event_id, filename):
    event_folder = os.path.join(UPLOAD_FOLDER, str(event_id))
    return send_from_directory(event_folder, filename)


@app.route("/events/<int:event_id>/find-my-photos", methods=["POST"])
@jwt_required()
def find_my_photos(event_id):

    if "image" not in request.files:
        return jsonify({"error": "User image required"}), 400

    user_image = request.files["image"]

    # Save user image
    os.makedirs(USER_UPLOAD_FOLDER, exist_ok=True)

    filename = secure_filename(user_image.filename)
    user_image_path = os.path.join(USER_UPLOAD_FOLDER, filename)

    user_image.save(user_image_path)

    # Crop user face
    user_faces_folder = os.path.join(USER_UPLOAD_FOLDER, "faces")
    os.makedirs(user_faces_folder, exist_ok=True)

    crop_count = crop_faces_from_image(user_image_path, user_faces_folder)

    if crop_count == 0:
        return jsonify({"error": "No face detected in uploaded image"}), 400

    user_face_path = os.path.join(user_faces_folder, os.listdir(user_faces_folder)[0])
    user_embedding = get_embedding(user_face_path)

    # Compare with event faces
    event_folder = os.path.join(UPLOAD_FOLDER, str(event_id))
    event_faces_folder = os.path.join(event_folder, "faces")

    # Auto-prepare event faces if missing.
    if not os.path.exists(event_faces_folder):
        os.makedirs(event_faces_folder, exist_ok=True)
        images = EventImage.query.filter_by(event_id=event_id).all()

        if not images:
            return jsonify({"error": "No images found for this event"}), 404

        prepared_count = 0
        for img in images:
            image_path = img.image_path

            # Fallback path resolution if stored path does not exist.
            if not os.path.exists(image_path):
                image_path = os.path.join(event_folder, os.path.basename(img.image_path))

            if not os.path.exists(image_path):
                continue

            prepared_count += crop_faces_from_image(image_path, event_faces_folder)

        if prepared_count == 0:
            return jsonify({"error": "No detectable faces found in event images"}), 404

    matched_images = set()

    for face_file in os.listdir(event_faces_folder):
        face_path = os.path.join(event_faces_folder, face_file)
        event_embedding = get_embedding(face_path)

        if is_same_person(user_embedding, event_embedding):
            if "__face_" in face_file:
                original_image = face_file.rsplit("__face_", 1)[0]
                matched_images.add(original_image)

    # Cleanup temp files
    for root, dirs, files in os.walk(USER_UPLOAD_FOLDER):
        for f in files:
            try:
                os.remove(os.path.join(root, f))
            except:
                pass
    print("MATCHED IMAGES:", list(matched_images))
    return jsonify({
        "matched_photos": list(matched_images)
    }), 200


# ------------------------------
# RUN SERVER
# ------------------------------
if __name__ == "__main__":
    app.run(debug=True, port=5000)
