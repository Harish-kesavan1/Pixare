import os
import cv2
import numpy as np
from deepface import DeepFace


def _prepare_face_for_save(face_array):
    """Normalize DeepFace face output into uint8 BGR for OpenCV."""
    face_img = np.asarray(face_array)

    # DeepFace commonly returns float images in [0, 1]. Handle already-uint8 too.
    if np.issubdtype(face_img.dtype, np.floating):
        face_img = np.clip(face_img, 0.0, 1.0) * 255.0
    else:
        face_img = np.clip(face_img, 0, 255)

    face_img = face_img.astype(np.uint8)

    # Support grayscale, RGB, and RGBA inputs.
    if face_img.ndim == 2:
        face_img = cv2.cvtColor(face_img, cv2.COLOR_GRAY2BGR)
    elif face_img.ndim == 3 and face_img.shape[2] == 4:
        face_img = cv2.cvtColor(face_img, cv2.COLOR_RGBA2BGR)
    elif face_img.ndim == 3 and face_img.shape[2] == 3:
        face_img = cv2.cvtColor(face_img, cv2.COLOR_RGB2BGR)
    else:
        raise ValueError(f"Unsupported face image shape: {face_img.shape}")

    return face_img


def crop_faces_from_image(image_path, output_folder):
    """
    Detects faces using RetinaFace (DeepFace).
    Crops and saves them into output_folder.
    Returns number of faces cropped.
    """

    os.makedirs(output_folder, exist_ok=True)

    try:
        faces = DeepFace.extract_faces(
            img_path=image_path,
            detector_backend="retinaface",
            enforce_detection=False,
            align=True,
        )
    except Exception as e:
        print("[ERROR] Face extraction error:", e)
        return 0

    if not faces:
        print("[WARN] No faces detected by RetinaFace")
        return 0

    count = 0

    for i, face in enumerate(faces):
        try:
            face_img = _prepare_face_for_save(face["face"])
        except Exception as e:
            print(f"[WARN] Skipping face {i + 1}: {e}")
            continue

        original_name = os.path.basename(image_path)
        face_path = os.path.join(output_folder, f"{original_name}__face_{i+1}.jpg")
        cv2.imwrite(face_path, face_img)
        count += 1

    print(f"[INFO] Cropped {count} face(s)")
    return count
