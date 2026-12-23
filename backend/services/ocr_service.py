"""Offline OCR Engine Service utilizing EasyOCR with hardware auto-detection for Telugu."""

import logging
from typing import Any, Dict, List, Tuple
import numpy as np
import torch
import easyocr
from backend.config import OCR_LANGUAGES, USE_GPU
from backend.utils.unicode_cleaner import normalize_telugu_text, find_auto_corrections

logger = logging.getLogger(__name__)

class BoundingItem:
    """Represents a recognized OCR text bounding box with spatial layout metrics."""

    def __init__(self, bbox: Any, text: str, conf: float):
        self.bbox = bbox
        self.text = text
        self.conf = conf
        xs = [p[0] for p in bbox]
        ys = [p[1] for p in bbox]
        self.x_min = min(xs)
        self.x_max = max(xs)
        self.y_min = min(ys)
        self.y_max = max(ys)
        self.y_mid = (self.y_min + self.y_max) / 2.0
        self.height = max(1.0, self.y_max - self.y_min)
        self.width = max(1.0, self.x_max - self.x_min)


class TeluguOCRService:
    """Manages EasyOCR reader initialization, GPU/CPU management, and Telugu text recognition."""

    def __init__(self, use_gpu: bool = USE_GPU):
        self.use_gpu = use_gpu
        self.reader = self._init_reader(self.use_gpu)

    def _init_reader(self, use_gpu: bool) -> easyocr.Reader:
        """Initializes the EasyOCR reader with fallback safety from GPU to CPU."""
        try:
            logger.info(f"[OCR Service] Initializing EasyOCR (Languages: {OCR_LANGUAGES}, GPU: {use_gpu})...")
            reader = easyocr.Reader(OCR_LANGUAGES, gpu=use_gpu, verbose=False)
            logger.info("[OCR Service] Engine initialized successfully.")
            return reader
        except Exception as e:
            if use_gpu:
                logger.warning(f"[OCR Service] GPU initialization error: {e}. Falling back to CPU...")
                self.use_gpu = False
                return easyocr.Reader(OCR_LANGUAGES, gpu=False, verbose=False)
            raise e

    def extract_text_from_image(
        self, image: np.ndarray, min_confidence: float = 0.15, is_handwritten: bool = False
    ) -> Dict[str, Any]:
        """Performs OCR on a preprocessed image and reconstructs Telugu text with reading order."""
        # EasyOCR text detection thresholds
        text_th = 0.22 if is_handwritten else 0.35
        low_th = 0.18 if is_handwritten else 0.25
        link_th = 0.28 if is_handwritten else 0.40
        slope_th = 0.25 if is_handwritten else 0.10

        raw_results: List[Tuple[Any, str, float]] = self.reader.readtext(
            image,
            text_threshold=text_th,
            low_text=low_th,
            link_threshold=link_th,
            slope_ths=slope_th,
            min_size=5,
        )

        filtered = []
        for bbox, text, conf in raw_results:
            t = text.strip()
            if not t or conf < min_confidence:
                continue
            # Filter out tiny non-Telugu edge artifacts (e.g. isolated quotes, half cut letters like '" un')
            has_te = any("\u0c00" <= c <= "\u0c7f" for c in t)
            
            # If it has no Telugu and is just 1-3 noisy symbols at the very edge, drop it
            if not has_te and len(t) <= 3 and conf < 0.45:
                continue

            filtered.append((bbox, t, float(conf)))

        if not filtered:
            return {"full_text": "", "elements": []}

        items = [BoundingItem(bbox, text, conf) for bbox, text, conf in filtered]
        
        # Sort items primarily by vertical midpoint then horizontal position
        sorted_items = sorted(items, key=lambda it: (it.y_mid, it.x_min))

        # Robust line clustering with strict horizontal collision detection
        lines: List[List[BoundingItem]] = []

        for item in sorted_items:
            placed = False
            best_line = None
            best_score = -float("inf")

            for line in lines:
                # 1. Horizontal collision check:
                # Only flag collision if two boxes overlap by a major fraction of width (>40%), indicating vertically stacked lines.
                # Adjacent words on the same line naturally share slight boundary padding (10-25px, <25% width).
                has_h_collision = False
                for other in line:
                    overlap_x = max(0.0, min(item.x_max, other.x_max) - max(item.x_min, other.x_min))
                    min_w = min(item.width, other.width)
                    overlap_x_ratio = overlap_x / min_w if min_w > 0 else 0
                    if overlap_x_ratio > 0.40 or (overlap_x > 50.0 and overlap_x_ratio > 0.25):
                        has_h_collision = True
                        break

                if has_h_collision:
                    continue

                # 2. Check vertical overlap and distance with the existing line
                line_y_mid = sum(x.y_mid for x in line) / len(line)
                line_avg_h = sum(x.height for x in line) / len(line)
                v_dist = abs(item.y_mid - line_y_mid)

                # Check max vertical overlap ratio with items in this line
                max_v_overlap_ratio = 0.0
                for other in line:
                    v_overlap = max(0.0, min(item.y_max, other.y_max) - max(item.y_min, other.y_min))
                    ratio = v_overlap / min(item.height, other.height)
                    if ratio > max_v_overlap_ratio:
                        max_v_overlap_ratio = ratio

                # Acceptance criteria: adjacent words share vertical overlap or close vertical center
                if max_v_overlap_ratio > 0.40 or v_dist < line_avg_h * 0.50:
                    score = max_v_overlap_ratio * 100.0 - v_dist
                    if score > best_score:
                        best_score = score
                        best_line = line
                        placed = True

            if placed and best_line is not None:
                best_line.append(item)
            else:
                lines.append([item])

        # CRITICAL: Sort lines top-to-bottom by vertical centroid
        lines.sort(key=lambda line: sum(x.y_mid for x in line) / len(line))

        elements_output = []
        text_lines = []

        for line in lines:
            # Sort words inside each line strictly from left-to-right
            line.sort(key=lambda item: item.x_min)
            line_text_parts = []
            for item in line:
                norm_text = normalize_telugu_text(item.text)
                if norm_text:
                    line_text_parts.append(norm_text)
                    elements_output.append({
                        "text": norm_text,
                        "confidence": round(item.conf, 3),
                        "box": [[int(p[0]), int(p[1])] for p in item.bbox],
                    })
            if line_text_parts:
                text_lines.append(" ".join(line_text_parts))

        full_text = normalize_telugu_text("\n".join(text_lines))

        if self.use_gpu and torch.cuda.is_available():
            torch.cuda.empty_cache()

        raw_ocr_string = " ".join([item.text for line in lines for item in line])
        corrections = find_auto_corrections(raw_ocr_string)

        return {
            "full_text": full_text,
            "elements": elements_output,
            "auto_corrections": corrections,
        }

