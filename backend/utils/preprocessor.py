"""Image preprocessing utilities optimized for Telugu script OCR."""

from pathlib import Path
from typing import Union
import cv2
import numpy as np
from PIL import Image

class ImagePreprocessor:
    """Handles image enhancement, dynamic upscaling, deskewing, and contrast optimization."""

    @staticmethod
    def to_cv2_image(image_input: Union[str, Path, bytes, np.ndarray, Image.Image]) -> np.ndarray:
        """Converts various image input types into standard BGR cv2 image."""
        if isinstance(image_input, (str, Path)):
            image_array = np.fromfile(str(image_input), dtype=np.uint8)
            img = cv2.imdecode(image_array, cv2.IMREAD_COLOR)
            if img is None:
                raise ValueError(f"Unable to read image from path: {image_input}")
            return img
        elif isinstance(image_input, bytes):
            image_array = np.frombuffer(image_input, dtype=np.uint8)
            img = cv2.imdecode(image_array, cv2.IMREAD_COLOR)
            if img is None:
                raise ValueError("Unable to decode image from bytes.")
            return img
        elif isinstance(image_input, Image.Image):
            rgb = np.array(image_input.convert("RGB"))
            return cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
        elif isinstance(image_input, np.ndarray):
            if len(image_input.shape) == 2:
                return cv2.cvtColor(image_input, cv2.COLOR_GRAY2BGR)
            return image_input
        else:
            raise TypeError(f"Unsupported image input type: {type(image_input)}")

    @staticmethod
    def dynamic_upscale(image: np.ndarray) -> np.ndarray:
        """Scales up very small cropped screenshots so that delicate Telugu guninthalu and vatthulu are distinct."""
        h, w = image.shape[:2]
        if h < 380 or w < 750:
            scale = min(2.0, max(1.3, 850.0 / max(1, w)))
            target_w = int(w * scale)
            target_h = int(h * scale)
            return cv2.resize(image, (target_w, target_h), interpolation=cv2.INTER_CUBIC)
        return image

    @staticmethod
    def deskew(image: np.ndarray) -> np.ndarray:
        """Detects tilt/skew in the document and rotates it back to horizontal alignment."""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)[1]

        coords = np.column_stack(np.where(thresh > 0))
        if len(coords) < 50:
            return image

        angle = cv2.minAreaRect(coords)[-1]
        if angle < -45:
            angle = -(90 + angle)
        elif angle > 45:
            angle = 90 - angle
        else:
            angle = -angle

        if abs(angle) < 0.5 or abs(angle) > 45:
            return image

        (h, w) = image.shape[:2]
        center = (w // 2, h // 2)
        M = cv2.getRotationMatrix2D(center, angle, 1.0)
        rotated = cv2.warpAffine(
            image, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE
        )
        return rotated

    @staticmethod
    def enhance_contrast(image: np.ndarray) -> np.ndarray:
        """Applies CLAHE to improve contrast and line sharpness."""
        lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        cl = clahe.apply(l)
        limg = cv2.merge((cl, a, b))
        return cv2.cvtColor(limg, cv2.COLOR_LAB2BGR)

    @staticmethod
    def sharpen_vattulu(image: np.ndarray) -> np.ndarray:
        """Applies adaptive unsharp masking to sharpen delicate bottom vattulu and loop ligatures."""
        gaussian = cv2.GaussianBlur(image, (0, 0), sigmaX=2.0)
        # Unsharp mask formula: sharpened = 1.35 * original - 0.35 * blurred
        sharpened = cv2.addWeighted(image, 1.35, gaussian, -0.35, 0)
        return sharpened

    @staticmethod
    def enhance_handwritten_ink(image: np.ndarray) -> np.ndarray:
        """Specialized pre-processing for handwritten Telugu text:
        1. Removes paper background shading, stains, and grain.
        2. Applies adaptive thresholding to isolate ink strokes.
        3. Gently dilates faint ink strokes to reconnect broken curves in Telugu loops and guninthalu.
        """
        try:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image
            # Background illumination leveling
            dilated = cv2.dilate(gray, np.ones((7, 7), np.uint8))
            bg = cv2.medianBlur(dilated, 21)
            diff = 255 - cv2.absdiff(gray, bg)
            norm = cv2.normalize(diff, None, alpha=0, beta=255, norm_type=cv2.NORM_MINMAX, dtype=cv2.CV_8UC1)

            # Adaptive Gaussian Binarization
            bin_img = cv2.adaptiveThreshold(
                norm, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 21, 10
            )

            # Morphological smoothing to heal hairline pen stroke breaks
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2, 2))
            healed = cv2.morphologyEx(bin_img, cv2.MORPH_OPEN, kernel)
            return cv2.cvtColor(healed, cv2.COLOR_GRAY2BGR)
        except Exception:
            return image

    def preprocess(
        self,
        image_input: Union[str, bytes, np.ndarray, Image.Image],
        enable_deskew: bool = True,
        enable_contrast: bool = True,
        is_handwritten: bool = False,
    ) -> np.ndarray:
        """Runs the complete preprocessing pipeline tailored for Telugu documents."""
        img = self.to_cv2_image(image_input)

        # 1. Dynamic upscaling for low-res screenshots and crops
        img = self.dynamic_upscale(img)

        # 2. Deskewing
        if enable_deskew:
            try:
                img = self.deskew(img)
            except Exception:
                pass

        # 3. Handwriting-specific ink enhancement OR printed contrast boost
        if is_handwritten:
            img = self.enhance_handwritten_ink(img)
        elif enable_contrast:
            try:
                img = self.enhance_contrast(img)
            except Exception:
                pass

        # 4. Adaptive Unsharp Masking for Telugu bottom vattulu & conjunct clarity
        try:
            img = self.sharpen_vattulu(img)
        except Exception:
            pass

        return img

