import numpy as np

# Facenet threshold for cosine distance is typically around 0.40.
# Slightly relaxed to improve recall for varied lighting/angles in event photos.
COSINE_THRESHOLD = 0.45


def _cosine_distance(e1, e2):
    e1 = np.asarray(e1, dtype=np.float32)
    e2 = np.asarray(e2, dtype=np.float32)

    n1 = np.linalg.norm(e1)
    n2 = np.linalg.norm(e2)
    if n1 == 0 or n2 == 0:
        return 1.0

    similarity = float(np.dot(e1, e2) / (n1 * n2))
    return 1.0 - similarity


def is_same_person(e1, e2, threshold=COSINE_THRESHOLD):
    distance = _cosine_distance(e1, e2)
    return distance < threshold
