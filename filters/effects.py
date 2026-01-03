
import cv2
import numpy as np

def apply_sepia(image):
    """
    Apply vintage sepia tone filter.
    
    Args:
        image: Input image in BGR format (numpy array)
    
    Returns:
        Sepia-toned image
    """
    # Sepia transformation matrix
    sepia_kernel = np.array([
        [0.272, 0.534, 0.131],  # Blue channel
        [0.349, 0.686, 0.168],  # Green channel
        [0.393, 0.769, 0.189]   # Red channel
    ])
    
    # Apply the sepia transformation
    sepia = cv2.transform(image, sepia_kernel)
    sepia = np.clip(sepia, 0, 255).astype(np.uint8)
    
    return sepia

def apply_vignette(image,vignette_power=3):
     """
    Apply vignette effect (darkened corners) with adjustable power.
    
    Args:
        image: Input BGR image
        vignette_power: Strength of vignette (higher = narrower bright area)
    
    Returns:
        Image with vignette effect
    """
     h, w = image.shape[:2]
    
    # Use vignette_power for Gaussian kernel
     kernel_x = cv2.getGaussianKernel(w, w/vignette_power)
     kernel_y = cv2.getGaussianKernel(h, h/vignette_power)
     kernel = kernel_y * kernel_x.T
    
     mask = kernel / kernel.max()
    
     vignette = image.copy().astype(np.float32)
     for i in range(3):
         vignette[:, :, i] *= mask
    
     return np.clip(vignette, 0, 255).astype(np.uint8)


def apply_deep_oil_painting(img, radius=1, dynRatio=1, texture_weight=0.1, stroke_intensity=1.5, color_boost=30):
    """
    Apply a professional deep oil painting effect.

    Args:
        img: Input BGR image
        radius: Brush stroke size (higher = bigger strokes)
        dynRatio: Dynamic ratio for oil painting quantization
        texture_weight: Strength of canvas texture
        stroke_intensity: How strong/directional the brush strokes are
        color_boost: Saturation boost for richer colors

    Returns:
        final: Professional deep oil painted image
    """

    if img is None:
        return None

    # Step 1: Base oil painting effect
    oil = cv2.xphoto.oilPainting(img, size=radius, dynRatio=dynRatio)

    # Step 2: Directional strokes using Sobel gradients
    gray = cv2.cvtColor(oil, cv2.COLOR_BGR2GRAY)
    grad_x = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
    grad_y = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
    magnitude = cv2.magnitude(grad_x, grad_y)
    angle = cv2.phase(grad_x, grad_y, angleInDegrees=True)

    # Create directional blur to simulate brush strokes
    brush_img = np.copy(oil)
    for i in range(0, oil.shape[0], radius):
        for j in range(0, oil.shape[1], radius):
            ang = angle[i, j]
            ksize = int(radius * stroke_intensity)
            if ksize % 2 == 0:
                ksize += 1
            M = cv2.getRotationMatrix2D((ksize//2, ksize//2), ang, 1)
            patch = oil[i:i+ksize, j:j+ksize]
            if patch.shape[0] != ksize or patch.shape[1] != ksize:
                continue
            patch = cv2.warpAffine(patch, M, (ksize, ksize), borderMode=cv2.BORDER_REFLECT)
            brush_img[i:i+ksize, j:j+ksize] = patch

    # Step 3: Enhanced canvas texture
    gray_brush = cv2.cvtColor(brush_img, cv2.COLOR_BGR2GRAY)
    canvas = cv2.Laplacian(gray_brush, cv2.CV_64F)
    canvas = cv2.convertScaleAbs(canvas)
    canvas = cv2.cvtColor(canvas, cv2.COLOR_GRAY2BGR)
    textured = cv2.addWeighted(brush_img, 1 - texture_weight, canvas, texture_weight, 0)

    # Step 4: Color richness
    hsv = cv2.cvtColor(textured, cv2.COLOR_BGR2HSV)
    hsv[:, :, 1] = cv2.add(hsv[:, :, 1], color_boost)  # saturation
    hsv[:, :, 2] = cv2.add(hsv[:, :, 2], int(color_boost/2))  # brightness
    final = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

    return final

# =======================
# Usage Example
# =======================
# img = cv2.imread("your_image.jpg")
# pro_oil = apply_pro_deep_oil_painting(img)
# cv2.imwrite("pro_deep_oil.jpg", pro_oil)

def apply_grayscale(image):
    """
    Convert image to grayscale (black and white).
    
    Args:
        image: Input image in BGR format (numpy array)
    
    Returns:
        Grayscale image in BGR format (3 channels for consistency)
    """
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    gray_bgr = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
    return gray_bgr
