import cv2
import os

face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)

def process_event_folder(event_folder):
    """
    Reads all images from an event folder,
    detects faces, draws boxes + numbers,
    saves output to processed/ folder
    """

    output_folder = os.path.join(event_folder, "processed")
    os.makedirs(output_folder, exist_ok=True)

    results = []

    for filename in os.listdir(event_folder):

        # skip processed folder itself
        if filename == "processed":
            continue

        # allow only images
        if not filename.lower().endswith((".jpg", ".jpeg", ".png")):
            continue

        image_path = os.path.join(event_folder, filename)
        output_path = os.path.join(output_folder, filename)

        img = cv2.imread(image_path)
        if img is None:
            continue

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        faces = face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.2,
            minNeighbors=7
        )

        for idx, (x, y, w, h) in enumerate(faces, start=1):
            # draw rectangle
            cv2.rectangle(
                img,
                (x, y),
                (x + w, y + h),
                (0, 255, 0),
                6
            )

            # label face count
            cv2.putText(
                img,
                f"Face {idx}",
                (x, y - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2
            )

        cv2.imwrite(output_path, img)

        results.append({
            "image": filename,
            "faces_detected": len(faces)
        })

    return results
