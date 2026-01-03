import cv2
import numpy as np
import onnxruntime as ort

def dodge(front, back):
    """
    Dodge blend mode: brightens the base color based on the blend color.
    Formula: result = base / (255 - blend)
    
    Args:
        front: Blend layer (numpy array)
        back: Base layer (numpy array)
    
    Returns:
        Dodged image
    """
    result = back * 255.0 / (255.0 - front + 1e-7)
    result = np.clip(result, 0, 255).astype(np.uint8)
    return result
def apply_pencil_sketch_bw(image, model_path="models/AnimeGANv3_PortraitSketch_25.onnx"):
    """
    Apply pencil sketch effect using AnimeGANv3 PortraitSketch ONNX model.
    
    Args:
        image: Input image (BGR format from OpenCV)
        model_path: Path to the ONNX model file
    
    Returns:
        Sketch image in BGR format
    """
    
    # Load ONNX model
    session = ort.InferenceSession(model_path, providers=['CUDAExecutionProvider', 'CPUExecutionProvider'])
    
    # Prepare input: resize to model input size (typically 512x512)
    h, w = image.shape[:2]
    input_size = 512
    resized = cv2.resize(image, (input_size, input_size))
    
    # Normalize to [-1, 1] range
    input_data = resized.astype(np.float32) / 127.5 - 1.0
    input_data = np.expand_dims(input_data, 0)
    
    # Run inference
    input_name = session.get_inputs()[0].name
    output_name = session.get_outputs()[0].name
    output = session.run([output_name], {input_name: input_data})[0]
    
    # Post-process output
    # Post-process output
    output = np.squeeze(output, 0)
    output = np.clip((output + 1.0) * 127.5, 0, 255).astype(np.uint8)
    # Resize back to original dimensions
    final = cv2.resize(output, (w, h))
    
    return final

def enhance_image(image,smooth=15):
    """Beautify / pencil soft shading with adjustable smooth level"""
    img = np.array(image)
    img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)

    # Smooth Colors
    smooth = max(1, int(smooth))
    smooth_img = cv2.bilateralFilter(img, d=smooth, sigmaColor=80, sigmaSpace=80)

    # Pencil Texture
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    inverted = 255 - gray
    blur = cv2.GaussianBlur(inverted, (21, 21), 0)
    pencil_texture = cv2.divide(gray, 255 - blur, scale=256)
    pencil_texture = cv2.cvtColor(pencil_texture, cv2.COLOR_GRAY2BGR)

    # Blend color + texture
    color_pencil = cv2.multiply(smooth_img, pencil_texture, scale=1/255)

    # Slight color boost
    hsv = cv2.cvtColor(color_pencil.astype(np.uint8), cv2.COLOR_BGR2HSV)
    hsv[:, :, 1] = cv2.multiply(hsv[:, :, 1], 1.25)
    hsv[:, :, 2] = cv2.multiply(hsv[:, :, 2], 1.10)
    final = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

    final = cv2.cvtColor(final, cv2.COLOR_BGR2RGB)
    return final


def apply_color_pencil(image):
    # Convert to OpenCV BGR
    img = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)

    # ---------- 1. Strong edges (pencil outlines) ----------
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    gray_blur = cv2.GaussianBlur(gray, (5, 5), 0)

    edges = cv2.Canny(gray_blur, 30, 120)
    edges = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)

    # ---------- 2. Color Quantization (pencil color blocks) ----------
    Z = img.reshape((-1, 3))
    Z = np.float32(Z)

    K = 18  # fewer colors = more pencil-like
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0)
    _, label, center = cv2.kmeans(Z, K, None, criteria, 10, cv2.KMEANS_RANDOM_CENTERS)

    quantized = center[label.flatten()]
    quantized = quantized.reshape(img.shape).astype(np.uint8)

    # ---------- 3. Add texture (simulated paper grain) ----------
    noise = np.random.normal(0, 18, img.shape).astype(np.int16)
    textured = cv2.add(quantized.astype(np.int16), noise, dtype=cv2.CV_8UC3)

    # ---------- 4. Slight desaturation = real colored pencil ----------
    hsv = cv2.cvtColor(textured, cv2.COLOR_BGR2HSV)
    hsv[:, :, 1] = hsv[:, :, 1] * 0.75  
    pencil_color = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

    # ---------- 5. Blend pencil color + outline ----------
    edges_inv = 255 - edges
    edges_inv = cv2.GaussianBlur(edges_inv, (3, 3), 0)

    final = cv2.multiply(pencil_color, edges_inv, scale=1/255)

    # Back to RGB for Streamlit
    final = cv2.cvtColor(final, cv2.COLOR_BGR2RGB)
    return final