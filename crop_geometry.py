"""Inverse-matrix camera viewfinder crop geometry and AI payload image optimizer.

Projects normalized UI viewfinder coordinates rendered inside a center-cropped
(FILL_CENTER) mobile/web camera preview accurately back to the rotated sensor bitmap,
adding an elastic 7% (min 28px) margin so boundary characters are never clipped.
"""

from __future__ import annotations

import io
from dataclasses import dataclass
from PIL import Image, ImageOps


@dataclass(frozen=True)
class CropRect:
    left: int
    top: int
    right: int
    bottom: int

    @property
    def width(self) -> int:
        return max(0, self.right - self.left)

    @property
    def height(self) -> int:
        return max(0, self.bottom - self.top)


def project_viewfinder_crop(
    sensor_width: int,
    sensor_height: int,
    preview_width: int,
    preview_height: int,
    norm_rect: tuple[float, float, float, float],
    rotation_degrees: int = 0,
    margin_ratio: float = 0.07,
    min_margin_px: int = 28,
) -> CropRect:
    """Inverse-map normalized preview box (l, t, r, b in 0..1) to sensor pixel coordinates.

    Matches PreviewView ScaleType.FILL_CENTER:
        scale = max(preview_w / rot_w, preview_h / rot_h)
        offset_x = (rot_w * scale - preview_w) / 2
        sensor_x = (preview_x + offset_x) / scale
    """
    if sensor_width <= 0 or sensor_height <= 0 or preview_width <= 0 or preview_height <= 0:
        raise ValueError("Sensor and preview dimensions must be positive.")

    norm_l, norm_t, norm_r, norm_b = norm_rect
    if not (0.0 <= norm_l < norm_r <= 1.0 and 0.0 <= norm_t < norm_b <= 1.0):
        raise ValueError("Normalized rect must satisfy 0 <= l < r <= 1 and 0 <= t < b <= 1.")

    rot_norm = rotation_degrees % 360
    is_swapped = rot_norm in (90, 270)
    rot_w = sensor_height if is_swapped else sensor_width
    rot_h = sensor_width if is_swapped else sensor_height

    scale = max(preview_width / float(rot_w), preview_height / float(rot_h))
    scaled_w = rot_w * scale
    scaled_h = rot_h * scale
    offset_x = (scaled_w - preview_width) / 2.0
    offset_y = (scaled_h - preview_height) / 2.0

    # UI pixel box -> rotated sensor coordinates
    ui_left = norm_l * preview_width
    ui_top = norm_t * preview_height
    ui_right = norm_r * preview_width
    ui_bottom = norm_b * preview_height

    raw_left = (ui_left + offset_x) / scale
    raw_top = (ui_top + offset_y) / scale
    raw_right = (ui_right + offset_x) / scale
    raw_bottom = (ui_bottom + offset_y) / scale

    span_x = max(1.0, raw_right - raw_left)
    span_y = max(1.0, raw_bottom - raw_top)
    margin_x = max(float(min_margin_px), span_x * margin_ratio)
    margin_y = max(float(min_margin_px), span_y * margin_ratio)

    left = max(0, int(round(raw_left - margin_x)))
    top = max(0, int(round(raw_top - margin_y)))
    right = min(rot_w, int(round(raw_right + margin_x)))
    bottom = min(rot_h, int(round(raw_bottom + margin_y)))

    if right <= left or bottom <= top:
        return CropRect(0, 0, rot_w, rot_h)
    return CropRect(left, top, right, bottom)


def optimize_image_for_ai(
    image_bytes: bytes,
    max_dim: int = 1600,
    quality: int = 85,
) -> bytes:
    """Apply EXIF orientation transpose, downscale to max_dim, and compress as JPEG."""
    img = Image.open(io.BytesIO(image_bytes))
    img = ImageOps.exif_transpose(img).convert("RGB")
    w, h = img.size
    longest = max(w, h)
    if longest > max_dim:
        scale = max_dim / float(longest)
        img = img.resize((int(round(w * scale)), int(round(h * scale))), Image.Resampling.LANCZOS)

    out = io.BytesIO()
    img.save(out, format="JPEG", quality=quality, optimize=True)
    return out.getvalue()


def crop_viewfinder_region(
    image_bytes: bytes,
    preview_width: int,
    preview_height: int,
    norm_rect: tuple[float, float, float, float],
    max_dim: int = 1600,
) -> tuple[bytes, CropRect]:
    """Crop EXIF-upright photo according to FILL_CENTER viewfinder projection and optimize for Vision LLM."""
    pil_img = ImageOps.exif_transpose(Image.open(io.BytesIO(image_bytes))).convert("RGB")
    w, h = pil_img.size
    rect = project_viewfinder_crop(
        sensor_width=w,
        sensor_height=h,
        preview_width=preview_width,
        preview_height=preview_height,
        norm_rect=norm_rect,
        rotation_degrees=0,
    )
    cropped = pil_img.crop((rect.left, rect.top, rect.right, rect.bottom))
    raw_buf = io.BytesIO()
    cropped.save(raw_buf, format="PNG")
    optimized = optimize_image_for_ai(raw_buf.getvalue(), max_dim=max_dim, quality=85)
    return optimized, rect
