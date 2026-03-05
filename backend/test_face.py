import os
from ml.face_crop import crop_faces_from_image

EVENT_FOLDER = "uploads/events/1"
FACES_FOLDER = os.path.join(EVENT_FOLDER, "faces")

for filename in os.listdir(EVENT_FOLDER):

    if filename in ["faces", "processed"]:
        continue

    if not filename.lower().endswith((".jpg", ".jpeg", ".png")):
        continue

    image_path = os.path.join(EVENT_FOLDER, filename)

    count = crop_faces_from_image(image_path, FACES_FOLDER)

    print(f"{filename} → cropped faces: {count}")
