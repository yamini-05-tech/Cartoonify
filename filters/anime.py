import cv2
import numpy as np
import onnxruntime as ort

MODEL_PATH_1 = "models/AnimeGANv2_Hayao.onnx"
MODEL_PATH_2 = "models/AnimeGANv3_Hayao_STYLE_36 (1).onnx"

session_1 = ort.InferenceSession(MODEL_PATH_1, providers=['CPUExecutionProvider'])
session_2 = ort.InferenceSession(MODEL_PATH_2, providers=['CPUExecutionProvider'])

def model_expected_layout(sess):
    inp = sess.get_inputs()[0]
    shape = inp.shape
    try:
        shape_filled = [(-1 if s is None else s) for s in shape]
        if len(shape_filled) == 4:
            if shape_filled[1] == 3:
                return "NCHW"
            if shape_filled[3] == 3:
                return "NHWC"
    except Exception:
        pass
    return "NHWC"

LAYOUT_1 = model_expected_layout(session_1)
LAYOUT_2 = model_expected_layout(session_2)

def preprocess_for_model(img, target_size=512, layout="NHWC"):
    """Preprocess with better quality preservation."""
    original_h, original_w = img.shape[:2]
    
    h, w = img.shape[:2]
    aspect = w / h
    if aspect > 1:
        new_w = target_size
        new_h = int(target_size / aspect)
    else:
        new_h = target_size
        new_w = int(target_size * aspect)
    
    img_resized = cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_CUBIC)
    
    pad_h = (target_size - new_h) // 2
    pad_w = (target_size - new_w) // 2
    img_padded = cv2.copyMakeBorder(img_resized, pad_h, target_size-new_h-pad_h, 
                                     pad_w, target_size-new_w-pad_w, 
                                     cv2.BORDER_CONSTANT, value=[0,0,0])
    
    img_rgb = cv2.cvtColor(img_padded, cv2.COLOR_BGR2RGB)
    img_norm = img_rgb.astype(np.float32) / 127.5 - 1.0
    
    if layout == "NCHW":
        img_trans = np.transpose(img_norm, (2, 0, 1)).astype(np.float32)
        input_array = np.expand_dims(img_trans, axis=0)
    else:
        input_array = np.expand_dims(img_norm.astype(np.float32), axis=0)
    
    return input_array, (original_h, original_w), (pad_h, pad_w, new_h, new_w)

def postprocess_from_model(output_array, original_size, padding_info):
    """Postprocess with padding removal and upsampling."""
    out = np.array(output_array)
    
    if out.ndim == 4:
        if out.shape[1] == 3:
            img = out.squeeze().transpose(1, 2, 0)
        elif out.shape[3] == 3:
            img = out.squeeze()
        else:
            img = out.squeeze()
    else:
        img = out.squeeze()
    
    img = (img + 1.0) * 127.5
    img = np.clip(img, 0, 255).astype(np.uint8)
    
    if img.ndim == 3 and img.shape[2] == 3:
        img_bgr = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)
    else:
        img_bgr = img
    
    pad_h, pad_w, new_h, new_w = padding_info
    img_bgr = img_bgr[pad_h:pad_h+new_h, pad_w:pad_w+new_w]
    
    img_bgr = cv2.resize(img_bgr, (original_size[1], original_size[0]), 
                         interpolation=cv2.INTER_CUBIC)
    return img_bgr

def apply_anime_filter(cv2_image, strength=1.0, blend_weight=0.5):
    """Apply anime filter blending both models."""
    inp_1, orig_size, pad_info = preprocess_for_model(cv2_image, target_size=512, layout=LAYOUT_1)
    inp_2, _, _ = preprocess_for_model(cv2_image, target_size=512, layout=LAYOUT_2)
    
    # Run both models
    input_name_1 = session_1.get_inputs()[0].name
    input_name_2 = session_2.get_inputs()[0].name
    
    outputs_1 = session_1.run(None, {input_name_1: inp_1})
    outputs_2 = session_2.run(None, {input_name_2: inp_2})
    
    anime_img_1 = postprocess_from_model(outputs_1[0], orig_size, pad_info)
    anime_img_2 = postprocess_from_model(outputs_2[0], orig_size, pad_info)
    
    # Blend both model outputs
    anime_img = cv2.addWeighted(anime_img_1, 1.0 - blend_weight, anime_img_2, blend_weight, 0)
    
    if strength >= 1.0:
        return anime_img
    elif strength <= 0.0:
        return cv2_image
    else:
        return cv2.addWeighted(cv2_image, 1.0 - strength, anime_img, strength, 0)