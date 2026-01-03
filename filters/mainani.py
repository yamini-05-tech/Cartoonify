import cv2
import numpy as np
import onnxruntime as ort

MODEL_PATH = "models/AnimeGANv3_JP_face.onnx"
session = ort.InferenceSession(MODEL_PATH, providers=["CPUExecutionProvider"])

def preprocess(img, size=512):
    img = cv2.resize(img, (size, size))
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    img = img.astype(np.float32) / 127.5 - 1.0
    img = np.expand_dims(img, axis=0)
    return img

def postprocess(out, original_size):
    out = out.squeeze()
    out = (out + 1) * 127.5
    out = np.clip(out, 0, 255).astype(np.uint8)
    out = cv2.cvtColor(out, cv2.COLOR_RGB2BGR)
    out = cv2.resize(out, original_size)
    return out

def apply_anime_jp_face(img):
    original_size = (img.shape[1], img.shape[0])
    inp = preprocess(img)
    out = session.run(None, {session.get_inputs()[0].name: inp})[0]
    result = postprocess(out, original_size)
    return result

# Example usage:
# img = cv2.imread("input.jpg")
# anime_img = apply_anime_full(img)
# cv2.imwrite("anime_full.jpg", anime_img)